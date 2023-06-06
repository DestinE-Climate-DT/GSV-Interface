from typing import Dict, Tuple, List, Any, BinaryIO, Optional, Union
from pathlib import Path
import warnings

import numpy as np
import xarray as xr
import pyfdb


from gsv.requests.checker import check_request
from gsv.requests.parser import parse_request
from gsv.requests import processor
from gsv.requests.utils import (
    split_request, filter_request
)
from gsv.message_iterator import MessageIterator
from gsv.decoder import decode_message, decode_grid
from gsv.interpolate import smmregrid, get_weights, get_weights_name
from gsv.grids import Grid, LonLatGrid
from gsv.exceptions import (
    MissingDatasetError, MissingGSVMessageError, MissingDatareaderError
)


class GSVRetriever:
    """
    Class to manage retrieval of GSV data from FDB.
    
    This class collects the basic functionalities of
    GSV interface for reading, decoding, and interpolating
    GRIB data stored in FDB.
    
    Attributes
    ----------
    fdb : pyfdb.FDB
        FDB instance for the GSV interface.
        It allows access to basic FDB operations:
        fdb.list, fdb.retrieve...
    request : dict
        Python dict containing the last processed request
        in a format pyfdb can read.
    datareader : pyfdb.DataRetriever
        File object returned by pyfdb that can access
        all the messages matching the request parsed to pyfdb.
    input_grid : gsv.Grid
        Instance of gsv.Grid object representing input grid
        (source grid of data in GSV).
    output_grid : gsv.Grid
        Instance of gsv.Grid object representing output grid
        (target grid if interpolation is requested).
        If no interpolation is requested, it defaults to input_grid.
    interpolation_method : str
        Descriptor of interpolation method used if interpolation
        is requested. Options are 'nn' (nearest neighbor) and
        'con' (first order conservative).
        If no interpolation is requested, it defaults to None.
    weights : dict[str, xr.Dataset]
        Dictionary to store weights datasets used during interpolation
        process.
    data_variables : dict[str, dict[str, xr.DataArray]]
        Nested dictionary to store all the decoded 2D DataArrays.
        Top level keys are variable names. Second level keys
        are vertical levels. Ex. {"sst": {"1000": array_1,
        "500": array_2}}.
    ds : xr.Dataset
        Resulting dataset after merging all DataArrays
        stored in `data_variables`.
    """

    MARS_KEYS = ['date', 'time', 'levtype', 'levelist', 'step', 'param',
                 'class', 'stream', 'domain', 'type', 'expver'
    ]

    def __init__(self):
        self.fdb = pyfdb.FDB()
        self.request = None
        self.datareader = None
        self.input_grid = None
        self.output_grid = None
        self.interpolation_method = None
        self.weights = {}
        self.data_variables = {}
        self.ds = None

    def _get_input_grid(self):
        """
        Get the original grid in which GSV is written.

        Note: currently it is hard-coded to return LonLatGrid(5000, 2500)
        as that is the grid in which testing FDB has been set.
        This implementation could change depending on what grid(s)
        we choose to store the final GSV data in. In the final version,
        some logic could be needed in order to identify the input_grid.
        """
        # Fail if no datareader has been used
        if self.datareader is None:
            raise MissingDatareaderError(self)

        iterator = MessageIterator(self.datareader)
        message = next(iterator)
        self.datareader.seek(0)
        self.input_grid = decode_grid(message)

    def _get_output_grid(self, request: Dict[str, Any]):
        """
        Get the output grid from the request.

        If the 'grid' key is present in request, target grid is
        interpreted as a regular lon/lat with the corresponding
        resolution in degrees. Value of 'grid' must be a list
        (or tuple) of two float numbers, representing the resolution
        (in degrees) along dimensions lon and lat respectively.

        If the 'grid' key is not present, target grid is equal to
        input grid.

        Arguments
        ---------
        request : dict
            Data request in Python dict format.
        """
        if 'grid' in request:
            deg_lon, deg_lat = request["grid"]
            ni = int(360.0 / deg_lon)
            nj = int(180.0 / deg_lat)
            self.output_grid = LonLatGrid(ni, nj)

        else:
            self.output_grid = self.input_grid

    def _get_interpolation_method(self, request: Dict[str, Any]):
        """
        Get the interpolation method from the request.

        Arguments
        ---------
        request : dict
            Data request in Python dict format.
        """
        self.interpolation_method = request.get('method')

    def _get_output_region(self, request: Dict[str, Any]):
        raise NotImplementedError(
            f"Selecting an output region is not supported."
        )

    def _list(self, request) -> pyfdb.ListIterator:
        """
        Call fdb-list to get a list of FDB messages matching request.

        Arguments
        ---------
        request: dict
            Dictionary with MARS keys to request.

        Returns
        -------
        pyfdb.ListIterator
            Iterator that runs over all the messages that match the
            given request, without reading the message content.
        """
        mars_request = filter_request(request, self.MARS_KEYS)
        return self.fdb.list(mars_request)

    def _retrieve(self, request) -> pyfdb.DataRetriever:
        """
        Call fdb-read to retrieve data from FDB.
        
        Arguments
        ---------
        request : dict
            Dictionary with MARS keys to requests.
        
        Returns
        -------
        pyfdb.Datareader
            File-like object that can be used to read
            over all the GRIB messages in FDB that match
            the request.
        """
        mars_request = filter_request(request, self.MARS_KEYS)
        return self.fdb.retrieve(mars_request)

    def _add_array(self, da: xr.DataArray):
        """
        Store new DataArray in data_variables.

        Arguments
        ---------
        da : xr.DataArray
            DataArray to be stored in the dat_variables
            directory
        """
        name = da.name
        level = da.height.values[0] if 'height' in da.dims else "sfc"

        if name not in self.data_variables:
            self.data_variables[name] = {}

        level_dict = self.data_variables[name]

        if level in level_dict:
            old_da = level_dict[level]
            new_da = xr.concat([old_da, da], dim='time')
            level_dict[level] = new_da
        else:
            level_dict[level] = da


    def _decode_messages(self):
        """
        Decode the GRIB messages contained in self.datareader.

        Iterate over all the GRIB messages contained in the
        file-like object self.datareader and decode each message
        individually to convert it in a xarray.DataArray.

        Each of the resulting DataArray is added to the 
        nested directory data_variables, with the corresponding
        variable name and vertical level as keys.
        """
        if self.datareader is None:
            raise MissingDatasetError(self)

        iterator = MessageIterator(self.datareader)

        for message in iterator:
            da = decode_message(message, self.input_grid)

            if self.interpolation_method is not None:
                weights_name = get_weights_name(
                    da, self.input_grid, self.output_grid,
                    self.interpolation_method
                    )

                if weights_name not in self.weights:
                    weights = get_weights(
                        da, self.input_grid, self.output_grid,
                        self.interpolation_method
                        )
                    self.weights[weights_name] = weights

                da = smmregrid.regrid(da, weights=self.weights[weights_name])

            self._add_array(da)

            # Report result
            level = da.height.values[0] if 'height' in da.dims else "sfc"
            timestamp = np.datetime_as_string(da.time.values[0], unit='s')
            print(
                f"Correctly decoded {da.name: <6} on level " \
                f"{level: <6} at {timestamp}"
                )

    def _create_dataset(self):
        """
        Merge all DatArrays in data_variables into a single Dataset.
        """
        self.ds = xr.Dataset()

        for name, level_dict in self.data_variables.items():

            if "sfc" in level_dict:
                da = level_dict["sfc"]
            else:
                da = xr.concat(list(level_dict.values()), dim="height")

            self.ds[name] = da

    def check_messages_in_fdb(self, request, process_request=False):
        """
        Check that all requested messages are available in FDB.

        Arguments
        ---------
        request : dict
            Request to check
        process_request : bool
            If True, request checker and processer are runned before
            checking messages in FDB. Default is False.
        """
        if process_request:
            request = parse_request(request)
            check_request(request)
            request = processor.process_request(request)

        request_list = split_request(request, self.MARS_KEYS)
        for req in request_list:
            if not list(self._list(req)):
                raise MissingGSVMessageError(
                    f"Missing message in FDB for MARS request: {req}"
                    )

    def request_data(
        self,
        request: Union[Dict, str],
        interpolate: Optional[Tuple[int]] = None,
        method: Optional[str] = 'nn'
        ) -> xr.Dataset:
        """
        Request GSV data as a xarray.Dataset

        Data is retrieved from FDB and transformed into a
        xarray Dataset with optional interpolation to a
        regular LonLat gird.

        Request can be specified as a Python Dict or as a
        Yaml file.

        Interpolation to a regular LonLat grid of an arbitrary
        resolution is possible. Available methods are 'nn'
        (nearest neighbor) and 'con' (conservative).

        Arguments
        ---------
        request : dict or str
            Request with data to retrieve.
            If dict, request is parsed as a Python dict
            If str, a path to Yaml file containing request
            is interpreted
        interpolate : (int, int), optional
            DEPRECATED. Please use instead a 'grid' value in request.
            Resolution of the output Grid. Tuple is interpreted
            as (Ni, Nj), where Ni is the number of points along
            x-direction and Nj, number of points along y-direction.
            If None, no interpolation is performed
        method : str, optional
            DEPRECATED. Please use instead a 'method' value in request.
            Interpolation method to use.
            Options are: 'nn' for 'nearest neighbor' or
            'con' for 'first order conservative'

        Returns
        -------
        xr.dataset
            A dataset containing all the variables, timesteps,
            and levels requested.
        """
        # Clean previous requests
        if self.ds is not None:
            self.clear_data()

        # Check and process request
        request = parse_request(request)
        check_request(request)
        self.request = processor.process_request(request)

        # Deprecation warning for old API -> Remove block in release 0.3.0
        if interpolate is not None:
            print(
                "DEPRECATION WARNING: Keyword arguments 'interpolate' "
                "and 'method' are deprecated and will not be supported "
                "in next releases. Please use instead the 'grid' and 'method' "
                "keys in the request."
                )
            if "grid" not in self.request:
                print(
                    "No 'grid' found on request. Keyword arguments "
                    "'interpolate', and 'method' will be used for "
                    "this request."
                    )
                ni, nj = interpolate
                self.request["grid"] =  (360.0/ni, 180.0/nj)
                self.method = method
            else:
                print(
                    "Found 'grid' on request. Keyword arguments "
                    "'interpolate' and 'method' will be omitted."
                    )

        # Check if messages are in FDB
        self.check_messages_in_fdb(self.request)

        # Retrieve data from FDB
        self.datareader = self._retrieve(self.request)

        # Identify input grid from datareader
        self._get_input_grid()

        # Set up interpolation if needed
        self._get_output_grid(self.request)
        self._get_interpolation_method(self.request)

        # Read and decode messages as xarray dataset
        self._decode_messages()
        self._create_dataset()
        
        return self.ds

    def to_netcdf(self, path: str='.'):
        """
        Dump the retrieved dataset into netCDF files.

        Different variables are stored as separated files
        for convenience.

        Files are automatically named with a regular pattern:
        '<variable_name>_<output_grid_identifier>.nc'.

        Arguments
        ---------
        path : str, optional
            Path of the directory where all
            the resulting netCDF will be written.
            Default value is '.' (current directory)
        """
        if self.ds is None:
            raise MissingDatasetError(self)
        
        root_dir = Path(path)
        root_dir.mkdir(parents=True, exist_ok=True)

        for variable in self.ds.data_vars:
            filename = root_dir / f"{variable}_{self.output_grid.grid_id}.nc"
            self.ds[variable].to_netcdf(filename)

    def clear_data(self, clear_weights=False):
        """
        Clear data of last request

        Arguments
        ---------
        clear_weights : bool, optional
            If true, loaded weights in self.weights
            are also cleared. Default is False
        """
        self.request = None
        self.output_grid = None
        self.interpolation_method = None
        self.data_variables = {}
        self.ds = None

        if clear_weights:
            self.weights = {}
