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
from gsv.exceptions import MissingDatasetError


class GSVRetriever:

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
        Get the original grid in which GSV is written

        Currently it is harcoded to return LonLatGrid(2560, 1280)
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
        Read from FDB and return a file-like object
        that can be used to access messages
        
        Currently it uses pyfdb to read from a local instance
        of a testing FDB. In the future this should be substitued
        by a call to polytope
        """
        return self.fdb.retrieve(request)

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
        Create a xarray Dataset using the DataArrays in the
        data_variables dictionary
        """
        self.ds = xr.Dataset()

        for name, level_dict in self.data_variables.items():
            da = xr.concat(list(level_dict.values()), dim="height")
            self.ds[name] = da

    def request_data(self, request, interpolate: Optional[Tuple[int]] = None,
                     method: Optional[str] = 'nn') -> xr.Dataset:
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

        # 
        self.datareader = self._retrieve(self.request)
        self._decode_messages()
        self._create_dataset()
        
        return self.ds

    def to_netcdf(self, path='.'):
        """
        Dump the content of the dataset into netCDF
        files splitted by variable.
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
        Missing docstrings
        """
        self.output_grid = None
        self.interpolation_method = None
        self.data_variables = {}
        self.ds = None

        if clear_weights:
            self.weights = {}