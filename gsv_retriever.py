from typing import Dict, Any, BinaryIO
import yaml

import xarray as xr

from message_iterator import MessageIterator
from xrutils import create_2d_array


def count_requested_valuess(request: Dict[str, Any], field: str) -> int:
    """
    NOT USED
    Count the number of requested values for a particular
    MARS field in the request
    """
    if isinstance(request[field], list):
        return len(request[field])

    return 1


def check_request(request: Dict[str, Any]):
    """
    Placeholder for future checks on MARS requests
    """
    pass


class GSVRetriever:

    def __init__(self):
        self.data_variables = {}
        self.config_path = "config.yaml"

        self.read_config()

    def read_config(self):
        with open(self.config_path, 'r') as f:
            txt = f.read()
            config = yaml.safe_load(txt)

        self.request = config["request"]
        self.interpolate = config["interpolate"]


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
        level = da.level.values[0]
        if name in self.data_variables:
            level_dict = self.data_variables[name]

            if level in level_dict:
                old_da = level_dict[level]
                new_da = xr.concat([old_da, da], dim='datetime')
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
            da = create_2d_array(message, self.interpolate)
            self._add_array(da)

    def _create_dataset(self):
        """
        Create a xarray Dataset using the DataArrays in the
        data_variables dictionary
        """
        self.ds = xr.Dataset()

        for name, level_dict in self.data_variables.items():
            da = xr.concat(list(level_dict.values()), dim="level")
            self.ds[name] = da
        
    def request_data(self, request: Dict[str, Any]) -> xr.Dataset:
        """
        Use the GSV Interface to request data from FDB and retrieve
        it as a xarray Dataset
        """
        check_request(request)
        self.request = request
        self.datareader = self._retrieve()
        self._decode_messages()
        self._create_dataset()
        
        return self.ds
