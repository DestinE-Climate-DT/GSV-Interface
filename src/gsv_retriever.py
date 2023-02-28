from typing import Dict, Tuple, Any, BinaryIO, Optional, Union

import xarray as xr

from message_iterator import MessageIterator
from xrutils import create_2d_array
import requests
from interpolate import smmregrid, get_weights, get_weights_name
from grids import LonLatGrid, HealpixGrid




class GSVRetriever:

    def __init__(self, request):
        self.data_variables = {}
        self.request = request
        self.input_grid = None
        self.output_grid = None
        self.interpolation_method = None
        self.weights = None
        self.ds = None

        # Check request
        self._check_request()

        # Identify input grid
        self.get_input_grid()

    @property
    def nlevels(self):
        """
        Number of requested levels
        """
        return requests.count_combinations(self.request, ["levelist"])

    @property
    def ntimesteps(self):
        """
        Number of requested timesteps
        """
        return requests.count_combinations(self.request, ["date", "time"])

    def _check_request(self):
        """
        Perform several checks to ensure
        request syntax is correct
        """
        requests.check_request(self.request)

    def get_input_grid(self):
        """
        Get the original grid in which GSV is written

        Currently it is harcoded to return LonLatGrid(1440, 721)
        """
        self.input_grid = LonLatGrid(2560, 1280)

    def _retrieve(self) -> BinaryIO:
        """
        Read from FDB and return a file-like object
        that can be used to access messages
        
        Currently it uses pyfdb to read from a local instance
        of a testing FDB. In the future this should be substitued
        by a call to polytope
        """
        import pyfdb
        fdb = pyfdb.FDB()
        return fdb.retrieve(self.request)

    def _add_array(self, da: xr.DataArray):
        """
        Add a given DataArray to the data_variables
        dictionary in the corresponding variable
        and vertical level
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
        Iterate over all messages, convert them to 
        xarray DataArrays and add them to the data_variables
        dictionary
        """
        iterator = MessageIterator(self.datareader)

        for message in iterator:
            da = create_2d_array(message, self.input_grid)

            if self.interpolation_method is not None:
                weights_name = get_weights_name(da, self.input_grid, self.output_grid, self.interpolation_method)

                if weights_name not in self.weights:
                    weights = get_weights(da, self.input_grid, self.output_grid, self.interpolation_method)
                    self.weights[weights_name] = weights

                da = smmregrid.regrid(da, weights=self.weights[weights_name])
            self._add_array(da)

            # Extra echo
            print(f"Correctly decoded {da.name} on level {da.height.values[0]} at {da.time.values[0]}")

    def _create_dataset(self):
        """
        Create a xarray Dataset using the DataArrays in the
        data_variables dictionary
        """
        self.ds = xr.Dataset()

        for name, level_dict in self.data_variables.items():
            da = xr.concat(list(level_dict.values()), dim="height")
            self.ds[name] = da

    def _clear_data(self):
        """
        Missing docstrings
        """
        self.ds = None
        self.output_grid = None
        self.weights = None

    def request_data(self, interpolate: Optional[Tuple[int]] = None,
                     method: Optional[str] = 'nn') -> xr.Dataset:
        """
        Use the GSV Interface to request data from FDB and retrieve
        it as a xarray Dataset
        """
        if self.ds is not None:
            self._clear_data()

        if interpolate is None:
            self.output_grid = self.input_grid
        else:
            print("Interpolatioon requested")
            print("Initializing interpolation features")
            self.output_grid = LonLatGrid(*interpolate)
            self.interpolation_method = method
            self.weights = {}

        self.datareader = self._retrieve()
        self._decode_messages()
        self._create_dataset()
        
        return self.ds

    @classmethod
    def from_yaml(cls, path):

        request = requests.load_yaml(path)
        return cls(request)
