from dataclasses import dataclass
import typing as T
import os
from pathlib import Path

import numpy as np
import xarray as xr
import eccodes as ecc

from gsv.exceptions import InvalidShapeError
from gsv.grids.grid import Grid, requires_coordinates


@dataclass
class UnstructuredGrid(Grid):
    """
    Docstrings
    """

    grid_name: str
    grid_type: str
    longitudes = None
    latitudes = None
    lon_corners = None
    lat_corners = None
    dims: T.ClassVar[T.List[str]] = ["time", "height", "ncells"]
    ATTRIBUTES = {}
    GRID_DEFINITION_ROOT: T.ClassVar[Path] = Path(
        os.environ["GRID_DEFINITION_PATH"]
    )
    GRID_DEFINITIONS: T.ClassVar[T.Dict[str, str]] = {
        "O80": "tco79_grid.nc",
        "O400": "tco399_grid.nc",
        "O1280": "tco1279_grid.nc",
        "O2560": "tco2559_grid.nc"
    }

    @property
    def grid_id(self) -> str:
        """
        CDO grid identifier: 
        """
        return self.grid_name
    
    @property
    def npix(self) -> int:
        """
        Number of pixels
        """
        return len(self.longitudes)

    @property
    @requires_coordinates
    def coords(self):
        """
        Dictionary mapping coordinate names and DataArrays.
        For unstructured: lon, lat.
        """
        lon = xr.DataArray(
            data=self.longitudes, dims={"ncells":self.npix},
            attrs={
                "standard_name": "longitude",
                "units": self.lon_units,
                "bounds": "lon_bounds"
            },
            name="lon"
        )

        lat = xr.DataArray(
            data=self.latitudes, dims={"ncells":self.npix},
            attrs={
                "standard_name": "latitudes",
                "units": self.lat_units,
                "bounds": "lat_bounds"
            },
            name="lat"
        )

        return {
            "lon": lon,
            "lat": lat
        }        


    @property
    @requires_coordinates
    def coord_bounds(self):
        """
        Dictionary mapping boundary coordinate names and DataArrays.
        For unstructured: lon_boudns, lat_bounds
        """
        lon_bounds = xr.DataArray(
            data=self.lon_corners,
            dims={"ncells": self.npix, "cell_corners": 4},
            attrs={"units": self.lon_units}, name="lon_bounds"
        )

        lat_bounds = xr.DataArray(
            data=self.lat_corners,
            dims={"ncells": self.npix, "cell_corners": 4},
            attrs={"units": self.lat_units}, name="lat_bounds"
        )

        return {
            "lon_bounds": lon_bounds,
            "lat_bounds": lat_bounds,
        }

    @property
    @requires_coordinates
    def full_coords(self) -> T.Dict[str, xr.DataArray]:
        """
        Docstrings
        """
        return self.coords | self.coord_bounds
    
    def compute_coordinates(self) -> None:
        """
        Read coordinates and bounds from predefined netCDF files.
        """
        if self.grid_name not in self.GRID_DEFINITIONS:
            raise Exception
        
        grid_filename = self.GRID_DEFINITIONS[self.grid_name]
        ds_grid = xr.open_dataset(
            self.GRID_DEFINITION_ROOT / grid_filename
        )

        # Read coord and bounds values
        self.longitudes = ds_grid.clon.values
        self.latitudes = ds_grid.clat.values
        self.lon_corners = ds_grid.clon_bnds.values
        self.lat_corners = ds_grid.clat_bnds.values

        # Read coord units
        self.lon_units = ds_grid.clon.units
        self.lat_units = ds_grid.clat.units


    @requires_coordinates
    def create_dummy_variable(self) -> xr.Dataset:
        """
        Create a dataset with a random valued data variable
        that fits into the grid.

        This is needed in order to generate the interpolation weights.
        """
        ds = self.create_empty_dataset()
        ds["dummy"] = ("ncells", np.random.rand(self.npix))
        return ds

    def read_values(self, msgid: int) -> np.ndarray:
        """
        Read the data values from the ecCodes handle msgid
        and reshape to match the Unstructured grid shape.

        Values are read from ecCodes as a flat array (1D).

        The result is turned with the same shape and order.
        """
        if self.longitudes is None:
            self.compute_coordinates()

        values = ecc.codes_get_array(msgid, "values")
        if len(values) != self.npix:
            raise InvalidShapeError

        return values
    
    def reshape_for_xarray(self, values: np.ndarray) -> np.ndarray:
        """
        Reshape the default values matrix to fit into the
        xarray DataArray shape.
        
        Input values matrix is expected to have shape (npix)
        while output matrix is expected to have shape (1, 1, npix)
        """
        return values.reshape(1, 1, self.npix)
