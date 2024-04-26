from typing import Dict, Tuple, List, Any, BinaryIO, Optional, Union
from pathlib import Path
import logging
import os

import numpy as np
import xarray as xr
import pyfdb
import io


from gsv.requests.parser import parse_request
from gsv.requests.utils import (
    split_request, filter_request, count_combinations
)
from gsv.iterator import MessageIterator, StreamMessageIterator
from gsv.decoder import decode_message, decode_grid, decode_level_reader
from gsv.interpolate import smmregrid, get_weights, get_weights_name
from gsv.grids import Grid, LonLatGrid
from gsv.area import RectangularAreaSelector
from gsv.fixer import Fixer
from gsv.exceptions import (
    MissingDatasetError, MissingGSVMessageError, MissingDatareaderError,
    MissingKeyError, InvalidLoggingLevelError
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
    datareader : BinaryIO
        Generic stream data type compatible with FDB datareader and Maestro data object, that can access
        all the messages matching the request parsed to pyfdb.
    engine : str
        Transport choice for data retrieval.
        Either "fdb" or "maestro"
    cdos : list
        Names string list of CDOs to retrieve, using maestro engine
    input_grid : gsv.grids.Grid
        Grid object representing input grid
        (source grid of data in GSV).
    output_grid : gsv.grids.Grid
        Grid object representing output grid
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
                 'class', 'stream', 'domain', 'type', 'expver', 'anoffset',
                 'dataset', 'activity', 'experiment', 'generation', 'model',
                 'realization', 'resolution', 'frequency', 'direction',
                 'year', 'month'
    ]

    def __init__(self, logging_level: Optional[str]="INFO"):
        """
        Constructor for GSVRetriever class.

        Arguments
        ---------
        logging_level : str
            Set level for log messages. Options are: DEBUG, INFO,
            WARNING, ERROR and CRITICAL. Default is INFO
        """
        self.fdb = pyfdb.FDB()
        self.request = None
        self.datareader = None
        self.engine = None
        self.cdos = None
        self.input_grid = None
        self.level_reader = None
        self.output_grid = None
        self.interpolation_method = None
        self.area = None
        self.weights = {}
        self.data_variables = {}
        self.ds = None
        self.iterator_class = MessageIterator
        self.logger = self._get_logger(logging_level=logging_level)

    def _get_logger(self, logging_level):
        """
        Get Logger object for GSVRetriever logs.

        Arguments
        ---------
        logging_level : str
            Minimum severity level for log messages to be printed.
            Options are 'DEBUG', 'INFO', 'WARNING', 'ERROR' and
            'CRITICAL'.

        Returns
        -------
        logging.Logger
            Logger object for GSVRetriever logs.
        """
        logging_level_copy = logging_level
        logging_level = logging_level.upper()
        if logging_level not in {
            'DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'
        }:
            raise InvalidLoggingLevelError(logging_level_copy)

        logger = logging.getLogger(__name__)
        logger.setLevel(getattr(logging, logging_level))

        if not logger.handlers:  # was the logger already initialized?
            formatter = logging.Formatter('%(levelname)s:%(name)s:%(message)s')
            stream_handler = logging.StreamHandler()
            stream_handler.setFormatter(formatter)
            logger.addHandler(stream_handler)
        return logger


    def _get_input_grid(self):
        """
        Get the original grid in which GSV is written.
        """
        # Fail if no datareader has been used
        if self.datareader is None:
            raise MissingDatareaderError(self)

        iterator = MessageIterator(self.datareader)

        # Raise custom error instead of StopIteration
        try:
            message = next(iterator)
        except StopIteration:
            raise MissingGSVMessageError(self.request)

        self.datareader.seek(0)
        self.input_grid = decode_grid(message)
        self.level_reader = decode_level_reader(message)

        # Log results
        self.logger.debug(
            f"Correctly decoded source grid: {self.input_grid}"
            )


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

        # Log results
        self.logger.debug(
            f"Output grid set to {self.output_grid}"
        )

    def _get_interpolation_method(self, request: Dict[str, Any]):
        """
        Get the interpolation method from the request.

        Arguments
        ---------
        request : dict
            Data request in Python dict format.
        """
        self.interpolation_method = request.get('method')
        self.logger.debug(
            f"Interpolation method set to {self.interpolation_method}"
        )

    def _get_output_area(self, request: Dict[str, Any]):
        """
        Get the output area region from the request.

        Arguments
        ---------
        request : dict
            Data request in Python dict format.
        """
        if 'area' in request:
            self.area = RectangularAreaSelector(request['area'])
            self.logger.debug(f"Output data will be cropped to {self.area}")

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
        return self.fdb.list(mars_request, duplicates=True, keys=True)

    def _retrieve(self, request=None) -> pyfdb.DataRetriever:
        """
        Dispatch retrieve operation to the chosen engine

        Returns
        -------
        pyfdb.Datareader
            File-like object that can be used to read
            over all the GRIB messages in FDB that match
            the request.
        """
        if request == None:
            request = self.request
        if self.engine == "maestro":
            self.datareader = self._retrieve_from_maestro()
        else:
            self.datareader = self._retrieve_from_fdb(request)
        return self.datareader

    def _retrieve_from_fdb(self, request) -> pyfdb.DataRetriever:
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

    def _retrieve_from_maestro(self) -> BinaryIO:
        """
        Retrieve data by demanding Maestro CDOs from list.

        Assumptions:
        - mstro_init() was already performed

        Returns
        -------
        BytesIO
            Generic stream containing requested GRIB messages
        """
        try:
            import maestro_core as M
        except:
            print("Could not import maestro package. Please double check $PYTHONPATH.")

        self.datareader = io.BytesIO()
        # Fill `el` with CDO handles, regardless of string or handle items in `self.cdos`
        el = {}
        for item in self.cdos:
            cdo_e = {}
            if isinstance(item, str):
                cdo_e["handle"] = M.mstro_cdo_declare(item,None)
                cdo_e["gsv_declare"] = True
                name = item
            else:
                cdo_e["handle"] = item
                cdo_e["gsv_declare"] = False
                name = M.mstro_cdo_attribute_get(cdo_e["handle"], M.MSTRO_ATTR_CORE_CDO_NAME, None)
            el[name] = cdo_e

        # Demand the subset of CDOs we just declared
        for cdo in el.values():
            if cdo["gsv_declare"] == True:
                M.mstro_cdo_require(cdo["handle"])
                cdo["request"] = M.mstro_cdo_demand_async(cdo["handle"])
        for cdo in el.values():
            if cdo["gsv_declare"] == True:
                M.mstro_request_wait(cdo["request"])

        # Write CDO data into the stream
        for cdo in el.values():
            data_len = M.mstro_cdo_attribute_get(cdo["handle"], M.MSTRO_ATTR_CORE_CDO_SCOPE_LOCAL_SIZE, None)
            assert data_len > 0
            data = M.mstro_cdo_attribute_get(cdo["handle"], M.MSTRO_ATTR_CORE_CDO_RAW_PTR, None)
            data_written = self.datareader.write(data)
            try:
                assert data_len == data_written
            except:
                raise Exception("Partial write for cdo `" + el.keys()[el.values().index(cdo)]+ "` into GSV stream ("+strlen(data_written)+ "out of " +str(data_len)+ ")")

        for cdo in el.values():
            if cdo["gsv_declare"] == True:
                M.mstro_cdo_dispose(cdo["handle"])

        self.datareader.flush()

        return self.datareader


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
        level = da.level.values[0] if 'level' in da.dims else "sfc"

        if name not in self.data_variables:
            self.data_variables[name] = {}

        level_dict = self.data_variables[name]

        if level not in level_dict:
            level_dict[level] = []

        level_dict[level].append(da)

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

        iterator = self.iterator_class(self.datareader)

        for message in iterator:

            # Decode grid and levels if needed
            if self.input_grid is None:
                self.input_grid = decode_grid(message)
                self.level_reader = decode_level_reader(message)
                self._get_output_grid(self.request)
                self._get_interpolation_method(self.request)

            da = decode_message(message, self.input_grid, self.level_reader)

            if self.interpolation_method is not None:
                weights_name = get_weights_name(
                    da, self.input_grid, self.output_grid,
                    self.interpolation_method
                    )

                if weights_name not in self.weights:
                    weights = get_weights(
                        da, self.input_grid, self.output_grid,
                        self.interpolation_method, self.logger
                        )
                    self.weights[weights_name] = weights

                da = smmregrid.regrid(da, weights=self.weights[weights_name])

            self._add_array(da)

            # Report result
            level = da.level.values[0] if 'level' in da.dims else "sfc"
            timestamp = np.datetime_as_string(da.time.values[0], unit='s')
            self.logger.debug(
                f"Correctly decoded {da.name: <6} on level " \
                f"{level: <6} at {timestamp}"
                )

        # Raise missing message error if no message has been decoded
        if self.input_grid is None:
            raise MissingGSVMessageError(self.request)

    def _create_dataset(self):
        """
        Merge all DatArrays in data_variables into a single Dataset.
        """
        if self.interpolation_method is None:
            self.ds = self.input_grid.create_empty_dataset()
        else:
            self.ds = xr.Dataset()

        for name, level_dict in self.data_variables.items():

            for level, timesteps in level_dict.items():
                level_dict[level] = xr.concat(timesteps, dim="time")

            # Check if this is really necessary. What about o2d?
            if "sfc" in level_dict:
                da = level_dict["sfc"]
            else:
                da = xr.concat(list(level_dict.values()), dim="level")

            self.ds[name] = da

    def check_messages_in_fdb(self, request, process_request=True):
        """
        Check that all requested messages are available in FDB.

        For performance improvement, only the number of expected
        and available messages messages is checked. If these two
        numbers do not match, an error is raised.

        Arguments
        ---------
        request : dict
            Request to check
        process_request : bool
            If True, request checker and processer are runned before
            checking messages in FDB. Default is True.
        """
        request = parse_request(request, process_request)
        request = filter_request(request, self.MARS_KEYS)

        # Catch missing messages in FDB
        n_expected_messages = count_combinations(request, self.MARS_KEYS)
        matching_messages = list(self._list(request))
        n_gsv_messages = len(matching_messages)

        if n_expected_messages != n_gsv_messages:
            raise MissingGSVMessageError(
                request,
                f"Some messages are not available in FDB and "
                "request cannot be fulfilled. "
                f"{n_expected_messages} were requested in request {request} "
                f"but only {n_gsv_messages} were found on FDB."
                )

        # Catch requests being too unespecific
        mars_keys_fdb = set(matching_messages[0]["keys"])

        # Ad hoc fix for ICON o2d and sfc data reporting levelist as MARS key
        if matching_messages[0]["keys"]["levtype"] == "o2d" and "levelist" in mars_keys_fdb:
            mars_keys_fdb.remove("levelist")

        if matching_messages[0]["keys"]["levtype"] == "sfc" and "levelist" in mars_keys_fdb:
            mars_keys_fdb.remove("levelist")

        missing_mars_keys = mars_keys_fdb - set(request)

        for key in missing_mars_keys:
            if matching_messages[0]["keys"][key]:
                raise MissingKeyError(
                    f"The following MARS keys are missing in the request: "
                    f"{missing_mars_keys}"
                    )
        
        self.logger.debug(
            f"All requested {n_expected_messages} messages are available "
            f"in FDB.")

    def request_data(
        self,
        request: Union[Dict, str],
        engine="fdb",
        cdos=None,
        check_messages_in_fdb=False,
        definitions=None,
        logging_level=None,
        report_valid_time=False,
        apply_fixer=False,
        use_stream_iterator=False
        ) -> xr.Dataset:
        """
        Request GSV data as a xarray.Dataset

        Data is retrieved from FDB or Maestro engine and transformed into a
        xarray Dataset with optional interpolation to a
        regular LonLat grid.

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
            If str, depending on `engine`:
            - "fdb": a path to Yaml file containing request to be
              interpreted.
            - "maestro": a CDO name to be demanded

        engine : str
            Transport choice for data retrieval.
            Either "fdb" or "maestro"

        cdos : list
            Names string list of CDOs to retrieve, using maestro engine

        check_messages_in_fdb : bool
            If True, messages are checked in FDB before trying
            data retrieval. Default is False.

        definitions : str
            Optional. Path to YAML file with defintions of extra
            short names and its GRIB paramIds. Short names not in
            default list will be appended. Short names that are already
            in the default list will be overwritten by the user defined
            ones (be careful with this). If None, only short names on
            default list can be used.
        
        report_valid_time : bool
            Optional. If True, resulting dataset will contain
            both `time` and `valid_time` as coordinates. If False,
            it will only contai `time` coordinate. Default is False.
            Warning: `valid_time` coordinate can contain incorrect
            values if both instantaneous and accumulated/averaged
            variables are mixed in the same reuqest.

        apply_fixer : bool
            Optional. If True, data will be passed through a data fixer
            defined in module `fixer`. This ifxer is a temporary
            workaround to some encoding problems on the original GRIB
            fields that could not be fixed on time for production runs.
            Default is False.

        use_stream_iterator : bool
            Docstrings

        Deprecated arguments
        --------------------
        logging_level : str
            Set level for log messages. Options are: DEBUG, INFO,
            WARNING, ERROR and CRITICAL. Default is INFO.
            Since version 0.11.0 , this argument should be passed
            to class constructor. 

        Returns
        -------
        xr.dataset
            A dataset containing all the variables, timesteps,
            and levels requested.
        """
        # Update logging_level with DeprecationWarning
        if logging_level is not None:
            self.logger = self._get_logger(logging_level=logging_level)
            self.logger.warning(
                f"DeprecationWarning: argument `logging_level` in "
                f"GSVRetriever.request_data() method is deprecated and "
                f"will no longer be available on future releases. Please "
                "specify logging_level on class constructor."
            )

        # Clean previous requests
        if self.ds is not None:
            self.clear_data()

        # Report parsed definitions file
        if definitions is None:
            self.logger.debug(
                "No short_name definitions file specified. Default "
                "definitions will be used for interpreting short names."
                )
        else:
            self.logger.debug(
                f"File {definitions} specified for short name definitons. "
                "Default definitions will be updated with the content of "
                "this file."
            )

        self.engine = engine.lower()
        if self.engine != "fdb" and self.engine != "maestro":
            raise Exception("Invalid engine argument")
        if self.engine == "maestro" and cdos == None or cdos == {}:
            raise Exception("cdos argument cannot be empty if maestro engine is specified")
        self.cdos = cdos

        # Check and process request
        self.request = parse_request(
            request, check_and_process=True, definitions=definitions)
        self.logger.debug(f"Checked and processed request: {self.request}")

        # Check if messages are in FDB
        if check_messages_in_fdb:
            self.check_messages_in_fdb(self.request, process_request=False)

        # Retrieve data using given engine
        self._retrieve()

        # Use StreamMessageIterator if requested
        if use_stream_iterator:
            self.logger.debug("Switching to StreamMessageIterator.")
            self.iterator_class = StreamMessageIterator

        else:
            # Identify input grid from datareader
            self._get_input_grid()

            # Set up interpolation if needed
            self._get_output_grid(self.request)
            self._get_interpolation_method(self.request)

        # Set up area selection if needed
        self._get_output_area(self.request)

        # Read and decode messages as xarray dataset
        self._decode_messages()
        self._create_dataset()

        # Drop valid_time
        if not report_valid_time:
            if 'valid_time' in self.ds.coords:
                self.ds = self.ds.drop('valid_time')

        else:
            self.logger.warning(
                "Valid_time coordinate can report incorrect values "
                "if instantaneous and accumulated/averaged variables "
                "are mixed in the same request."
            )

        # Crop if needed
        if self.area is not None:
            self.ds = self.area.select_area(self.ds)

        # Apply post-reading fixer if requested
        if apply_fixer:
            if "model" in self.request:  # For backwards comp. with old DGOV
                fixer = Fixer(self.request["model"])
                self.ds = fixer.apply(self.ds)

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
        self.logger.debug(f"Cleaning previously retrieved data")
        self.request = None
        self.output_grid = None
        self.interpolation_method = None
        self.data_variables = {}
        self.ds = None

        if clear_weights:
            self.weights = {}
