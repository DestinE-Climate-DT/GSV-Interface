from typing import Dict, Tuple, List, Any, BinaryIO, Optional, Union
import typing as T
import numpy as np
import xarray as xr
from pathlib import Path
import pyfdb

from gsv import requests
from gsv.message_iterator import MessageIterator
from gsv.decoder import decode_message
from gsv.interpolate import smmregrid, get_weights, get_weights_name
from gsv.grids import LonLatGrid
from gsv.exceptions import InvalidInterpolationMethodError, MissingDatasetError


class GSVRetriever:
    """
    Class to manage retrieval of GSV data from FDB.
    
    This class collects the basuc functionalities of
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
    input_grid : gsv.Grid
        Instance of gsv.Grid object representing input grid
        (source grid of data in GSV).
    output_grid : gsv.Grid
        Instance of gsv.Grid object representing output grid
        (target grid if interpoaltion is requested).
        If no interpolation is requested, it defaults to input_grid.
    interpolation_method : str
        Descriptor of inteprolation method used if interpolation
        is requested. Options are 'nn' (nearest neighbor) and
        'con' (first order conservative).
        If no interpolation is requested, it defualts to None.
    weights : dict[str, xr.Dataset]
        Dictionary to store weights datasets used during interpolation
        process.
    data_variables : dict[str, dict[str, xr.DataArray]]
        Nested dictionary to store all the decoded 2D DataArrays.
        Top level keys are variable names. Second level keys
        are vertical levels. Ex. {"sst": {"1000": array_1, "500": array_2}}.
    ds : xr.Dataset
        Resulting dataset after merging all DataArrays
        stored in `data_variables`.
    """

    def __init__(self):
        self.fdb = pyfdb.FDB()
        self.request = None
        self.input_grid = None
        self.output_grid = None
        self.interpolation_method = None
        self.weights = {}
        self.data_variables = {}
        self.ds = None

    def _get_input_grid(self):
        """
        Get the original grid in which GSV is written.

        Note: currently it is harcoded to return LonLatGrid(2560, 1280), as
        it is the grid in which testing FDB has been set. This implementation
        could change depending on what grid(s) we choose to store the final
        GSV data in. In the final version, some logic could be needed
        in order to identify the input_grid.
        """
        self.input_grid = LonLatGrid(2560, 1280)

    def _list(self, list_request=None) -> pyfdb.ListIterator:
        """
        Docstrings
        """
        if list_request is not None:
            return self.fdb.list(list_request)
        return self.fdb.list()

    def _retrieve(self, request) -> pyfdb.DataRetriever:
        """
        Call fdb-read to retrieve data from FDB.
        
        Arguments
        ---------
        request : dict
            Dictionary with MARS keys to requests
            MARS key values must be either strings
            or list of strings.
        
        Returns
        -------
        pyfdb.Datareader
            File-like object that can be used to read
            over all the GRIB messages in FDB that matches
            the request
        """
        return self.fdb.retrieve(request)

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
        level = da.height.values[0]
        if name in self.data_variables:
            level_dict = self.data_variables[name]

            if level in level_dict:
                old_da = level_dict[level]
                new_da = xr.concat([old_da, da], dim='time')
                level_dict[level] = new_da
            else:
                level_dict[level] = da

        else:
            self.data_variables[name] = {
                level: da
            }

    def _decode_messages(self):
        """
        Decode the GRIB messages contained in self.datareader.

        Iterate over all the GRIB messages contained in the
        flle-like object self.datareader and decode each message
        individually to cenvert it in a xarray.DataArray.

        Each of the resulting DataArray is added to the 
        nested dicrectory data_variables, with the corresponding
        variable name and vertical level as keys.
        """
        if not hasattr(self, "datareader"):
            raise Exception("No data to retrieve from GSV")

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
            timestamp = np.datetime_as_string(da.time.values[0], unit='s')
            print(
                f"Correctly decoded {da.name: <6} on level " \
                f"{da.height.values[0]: <6} at {timestamp}"
                )

    def _create_dataset(self):
        """
        Merge all DatArrays in data_variables into a single Dataset.
        """
        self.ds = xr.Dataset()

        for name, level_dict in self.data_variables.items():
            da = xr.concat(list(level_dict.values()), dim="height")
            self.ds[name] = da

    def request_data(
        self,
        request: Dict,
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
            MARS request with data to retrieve.
            If dict, request is parsed as a Python dict
            If str, a path to Yaml file containing request
            is interpreted
        interpolate : (int, int), optional
            Resolution of the output Grid. Tuple is interpreted
            as (Ni, Nj), where Ni is the number of points along
            x-direction and Nj, number of points along y-direction.
            If None, no interpolation is performed
        method : str, optional
            Interpolation method to use.
            Options are: 'nn' for 'nearest neighbor' or
            'con' for 'first order conservative'

        Returns
        -------
        xr.dataset
            A dataset containing all the variables, timesteps,
            and levels requested.
        """
        # Check and process request
        request = requests.parse_request(request)
        self.request = request

        if method not in {'nn', 'con'}:
            raise InvalidInterpolationMethodError(method)

        # Clean previous requests
        if self.ds is not None:
            self.clear_data()

        # Identify input grid
        self._get_input_grid()

        # Set up interpolation if needed
        if interpolate is not None:
            self.output_grid = LonLatGrid(*interpolate)
            self.interpolation_method = method
        else:
            self.output_grid = self.input_grid
            self.interpoaltion_method = None

        # Retrieve and process data
        self.datareader = self._retrieve(self.request)
        self._decode_messages()
        self._create_dataset()
        
        return self.ds

    def to_netcdf(self, path: str='.'):
        """
        Dump the retrieved dataset into netCDF files.

        Differet variables are stored as separated files
        for convenience.

        Files are automatically named with a regular pattern:
        '<variable_name>_<output_grid_identifier>.nc'.

        Arguments
        ---------
        Path : str, optional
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