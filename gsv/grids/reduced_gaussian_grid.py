from dataclasses import dataclass
import typing as T

import numpy as np
import xarray as xr
import eccodes as ecc

from gsv.exceptions import InvalidShapeError
from gsv.grids.grid import Grid


@dataclass
class ReducedGaussianGrid(Grid):
    """
    Docstrings
    """

    longitudes: np.ndarray
    latitudes: np.ndarray
    lon_corners: None
    lat_corners: None
    grid_name: str
    dims: T.ClassVar[T.List[str]] = ["time", "height", "ncells"]
    grid_type: T.ClassVar[str] = "reduced_gg"
    ATTRIBUTES = {}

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
    def coords(self) -> T.Dict[str, xr.DataArray]:
        """
        Docstrings
        """
        lon = xr.DataArray(
            data=self.longitudes, dims={"ncells":self.npix},
            attrs={
                "standard_name": "longitude",
                "units": "degrees",
            },
            name="lon"
        )

        lat = xr.DataArray(
            data=self.latitudes, dims={"ncells":self.npix},
            attrs={
                "standard_name": "latitudes",
                "units":"degrees"
            },
            name="lat"
        )

        return {
            "lon": lon,
            "lat": lat
        }
    
    def compute_coordinates(self) -> None:
        """
        Docstrings
        """
        pass

    def create_dumyy_variable(self) -> xr.Dataset:
        """
        Docstrings
        """
        ds = self.create_empty_dataest()
        ds["dummy"] = ("ncells", np.random.rand(self.npix))
        return ds

    def read_values(self, msgid: int) -> np.ndarray:
        """
        Docstrings
        """
        values = ecc.codes_get_array(msgid, "values")
        if len(values) != self.npix:
            raise InvalidShapeError

        return values
    
    def reshape_for_xarray(self, values: np.ndarray) -> np.ndarray:
        """
        Docstrings
        """
        return values.reshape(1, 1, self.npix)