from abc import ABC, abstractmethod
from dataclasses import dataclass
import typing as T

import numpy as np
import eccodes as ecc
import healpy as hp
import xarray as xr

from gsv.exceptions import InvalidShapeError


def requires_coordinates(method: T.Callable) -> T.Callable:
    """
    Decorator for methods that require grid coordinates
    to be already computed
    """
    def wrapper(grid, *args, **kwargs):
        if grid.longitudes is None:
            grid.compute_coordinates(*args, **kwargs)
        return method(grid, *args, **kwargs)
    return wrapper


@dataclass
class Grid(ABC):


    @property
    @abstractmethod
    def grid_id(self) -> str:
        """
        CDO grid identificator
        """

    @property
    @abstractmethod
    def npix(self) -> int:
        """
        Number of pixels
        """

    @property
    @abstractmethod
    def coords(self) -> T.Dict[str, xr.DataArray]:
        """
        Dictionary mapping coordinate names and DataArrays
        """

    @abstractmethod
    def compute_coordinates(self) -> None:
        """
        Compute the coordinates of the grid using the
        grid-defining instance variables
        """

    @abstractmethod
    def create_dummy_variable(self) -> xr.Dataset:
        """
        Create a dataset with a random valued data variable
        that fits into the grid.

        This is needed in order to generate the interpolation weights.
        """

    @abstractmethod
    def read_values(self, msgid: int) -> np.ndarray:
        """
        Read the data values from the ecCodes handle msgid
        and reshape to match the grid shape.
        """

    @abstractmethod
    def reshape_for_xarray(self, values: np.ndarray) -> np.ndarray:
        """
        Reshape the given values to match the shape
        expected by xarray
        """

    @requires_coordinates
    def create_empty_dataset(self):
        """
        Create a xarray dataset with no data variables and
        the coordinates for the horizontal dimensions
        """
        return xr.Dataset(data_vars=None, coords=self.coords, attrs={})


@dataclass
class LonLatGrid(Grid):
    """
    A class to represent a regular LonLat Grid

    Attributes
    ----------
    ni : int
        Number of grid points along x-direction
    nj : int
        Number of grid points along y-direction
    longitudes : np.ndarray
        1-D array representing the x-coordinate values
    latitudes : np.ndarray
        1-D array representing the y-coordinate values
    dims : List[str]
        Set of dimensions that a xarray.Dataset with
        this gridshould have
    gridtype : str
        Indicator for type of grid
    ATTRIBUTES : List[str]
        List of GRIB keys specific to this grid
    grid_id : str
        CDO grid identificator
    npix : int
        Number of pixels of grid
    """

    ni: int
    nj: int
    longitudes = None
    latitudes = None
    dims: T.ClassVar[T.List[str]] = ["height", "time", "lat", "lon"]
    grid_type: T.ClassVar[str] = "regular_ll"
    ATTRIBUTES: T.ClassVar[T.List[str]] = [
        "Nx",
        "iDirectionIncrementInDegrees",
        "iScansNegatively",
        "longitudeOfFirstGridPointInDegrees",
        "longitudeOfLastGridPointInDegrees",
        "Ny",
        "jDirectionIncrementInDegrees",
        "jPointsAreConsecutive",
        "jScansPositively",
        "latitudeOfFirstGridPointInDegrees",
        "latitudeOfLastGridPointInDegrees",
    ]

    @property
    def grid_id(self) -> str:
        """
        CDO grid identificator: r<Ni>x<Nj>
        """
        return f"r{self.ni}x{self.nj}"

    @property
    def npix(self) -> int:
        """
        Number of pixels
        """
        return self.ni * self.nj

    @property
    @requires_coordinates
    def coords(self) -> T.Dict[str, xr.DataArray]:
        """
        Dictionary mapping coordinate names and DataArrays.
        For LonLat: lon, lat.
        """
        lon =  xr.DataArray(
            data=self.longitudes, dims={'lon': self.ni},
            attrs={
                "standard_name": "longitude",
                "units": "degrees",
            },
            name="lon"
        )

        lat =  xr.DataArray(
            data=self.latitudes, dims={'lat': self.nj},
            attrs={
                "standard_name": "latitude",
                "units": "degrees"
            },
            name="lat"
        )

        return {
            "lon": lon,
            "lat": lat
        }

    def compute_coordinates(self) -> None:
        """
        Compute the coordinates of the grid using the
        grid-defining instance variables.
        For LonLat: lon, lat
        """
        self.longitudes = np.linspace(0.0, 360.0, self.ni, endpoint=False)
        self.latitudes = np.linspace(90.0, -90.0, self.nj)

    @requires_coordinates
    def create_dummy_variable(self) -> xr.Dataset:
        """
        Create a dataset with a random valued data variable
        that fits into the grid.

        This is needed in order to generate the interpolation weights.
        """
        ds = self.create_empty_dataset()
        ds["dummy"] = (("lon", "lat"), np.random.rand(self.ni, self.nj))
        return ds

    def read_values(self, msgid: int) -> np.ndarray:
        """
        Read the data values from the ecCodes handle msgid
        and reshape to match the LonLat grid shape.

        Values are read from ecCodes as a flat array (1D), where
        indices go on Fortran order (first index varies fastest).

        The result is returned as 2D array of shape (ni, nj)
        """
        # Read array
        values = ecc.codes_get_array(msgid, "values")

        # Reshape array
        try:
            values = values.reshape(self.ni, self.nj, order='F')
        except ValueError:
            raise InvalidShapeError(
                self.grid_id, self.ni * self.nj, len(values)
                )

        return values

    def reshape_for_xarray(self, values: np.ndarray) -> np.ndarray:
        """
        Reshape the default values matrix to fit into the
        xarray DataArray shape.
        
        Input values matrix is expected to have shape (ni x nj)
        while output matrix is expected to have shape (1, 1, Nj, Ni)
        """
        values = values.transpose()
        return values.reshape(1, 1, self.nj, self.ni)


@dataclass
class HealpixGrid(Grid):

    nside: int
    nest: bool
    longitudes = None
    latitudes = None
    lon_corners = None
    lat_corners = None
    dims: T.ClassVar[T.List[str]] = ["height", "time", "ncells"]
    grid_type: T.ClassVar[str] = "healpix"
    ATTRIBUTES = {}

    @property
    def grid_id(self) -> str:
        """
        CDO grid identificator: hp<Nside>
        """
        return f"hp{self.nside}"

    @property
    def npix(self) -> int:
        """
        Number of pixels
        """
        return 12 * self.nside**2

    @property
    @requires_coordinates
    def coords(self) -> T.Dict[str, xr.DataArray]:
        """
        Dictionary mapping coordinate names and DataArrays.
        For healpix: lon, lat, lon_bounds, lat_bounds
        """
        lon =  xr.DataArray(
            data=self.longitudes, dims={"ncells":self.npix},
            attrs={
                "standard_name": "longitude",
                "units": "degrees",
                "bounds":"lon_bounds"
            },
            name="lon"
        )

        lat =  xr.DataArray(
            data=self.latitudes, dims={"ncells":self.npix},
            attrs={
                "standard_name": "latitude",
                "units": "degrees",
                "bounds": "lat_bounds"
            },
            name="lat"
        )

        lon_bounds = xr.DataArray(
            data=self.lon_corners,
            dims={"ncells": self.npix, "cell_corners": 4},
            attrs={"units": "degrees"}, name="lon_bounds"
        )

        lat_bounds = xr.DataArray(
            data=self.lat_corners,
            dims={"ncells": self.npix, "cell_corners": 4},
            attrs={"units": "degrees"}, name="lat_bounds"
        )

        return {
            "lon": lon,
            "lat": lat,
            "lon_bounds": lon_bounds,
            "lat_bounds": lat_bounds
        }

    def compute_coordinates(self) -> None:
        """
        Compute the coordinates of the grid using the
        grid-defining instance variables.
        For healpix: lon, lat, lon_bounds, lat_bounds
        """
        # Cell centers
        self.longitudes, self.latitudes = hp.pixelfunc.pix2ang(
            self.nside, np.arange(self.npix), self.nest, lonlat=True
        )

        # Cell corner position vector in unit sphere. Shape(npix, 3, 4)
        bounds_vec = hp.boundaries(
            self.nside, np.arange(self.npix), step=1, nest=self.nest
            )

        # Flatten cell number and cell corner dims. Shape(npix*4, 3)
        bounds_2d = bounds_vec.transpose(0, 2, 1).reshape(self.npix * 4, 3)
        
        # Convert position vectors into lon/lat angles in degrees
        lon_flat, lat_flat = hp.vec2ang(bounds_2d, lonlat=True)

        # Reshape bounds to shape (npix, 4) (4 corners per pixel)
        self.lon_corners = lon_flat.reshape(self.npix, 4)
        self.lat_corners = lat_flat.reshape(self.npix, 4)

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
        and reshape to match the HealPix grid shape.

        Values are read from ecCodes as a flat array (1D), where
        indiceds go on <RING/NESTED> order.

        The result is turned with the same shape and order.
        """
        values = ecc.codes_get_array(msgid, "values")
        return values

    def reshape_for_xarray(self, values: np.ndarray) -> np.ndarray:
        """
        Reshape the default values matrix to fit into the
        xarray DataArray shape.
        
        Input values matrix is expected to have shape (npix)
        while output matrix is expected to have shape (1, 1, npix)
        """
        return values.reshape(1, 1, self.npix)
