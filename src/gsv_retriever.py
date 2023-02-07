from typing import Dict, Tuple, Any, BinaryIO, Optional, Union

import xarray as xr

from message_iterator import MessageIterator
from xrutils import create_2d_array
import requests
from interpolate import remapbil


class GSVRetriever:

    def __init__(self, request):
        self.data_variables = {}
        self.request = request

        # Check request
        self._check_request()

    def _check_request(self):
        """
        Perform several checks to ensure
        request syntax is correct
        """
        requests.check_request(self.request)

    def _retrieve(self) -> BinaryIO:
        """
        Read from FDB and return a file-like object
        that can be used to access messages"""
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

    def _decode_messages(self, interpolate=None):
        """
        Iterate over all messages, convert them to 
        xarray DataArrays and add them to the data_variables
        dictionary
        """
        iterator = MessageIterator(self.datareader)

        for message in iterator:
            da = create_2d_array(message, interpolate)

            if interpolate is not None:
                da = remapbil(da, interpolate)
            self._add_array(da)

    def _create_dataset(self):
        """
        Create a xarray Dataset using the DataArrays in the
        data_variables dictionary
        """
        self.ds = xr.Dataset()

        for name, level_dict in self.data_variables.items():
            da = xr.concat(list(level_dict.values()), dim="height")
            self.ds[name] = da
        
    def request_data(self, interpolate: Optional[Tuple[int]] = None) -> xr.Dataset:
        """
        Use the GSV Interface to request data from FDB and retrieve
        it as a xarray Dataset
        """
        self.datareader = self._retrieve()
        self._decode_messages(interpolate)
        self._create_dataset()
        
        return self.ds

    @classmethod
    def from_yaml(cls, path):

        request = requests.load_yaml(path)
        return cls(request)
