from abc import ABC, abstractmethod
from dataclasses import dataclass
from scipy import interpolate
import typing as T

import numpy as np
import eccodes as ecc

from interpolate import lonlat2lonlat


@dataclass
class Grid(ABC):

    @abstractmethod
    def read_coordinates(self):
        pass

    @abstractmethod
    def read_values(self):
        pass


@dataclass
class LonLatGrid(Grid):

    ni: int
    nj: int
    longitudes: T.Optional[np.array] = None
    latitudes: T.Optional[np.array] = None
    dims: T.ClassVar[T.List[str]] = ["level", "datetime", "lat", "lon"]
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

    def compute_coordinates(self):
        """
        Compute the longitudes and latitudes coordinates based
        on the resoluition parameters ni and nj
        """
        self.longitudes = np.linspace(0.0, 360.0, self.ni, endpoint=False)
        self.latitudes = np.linspace(90.0, -90.0, self.nj)

        return {"lon": self.longitudes, "lat":self.latitudes}


    def read_coordinates(self, msgid: int):
        """
        Read the longitude and latitude coordinates
        from the ecCodes handle msgid.
        """
        # Read arrays
        longitudes = ecc.codes_get_array(msgid, "longitudes")
        latitudes = ecc.codes_get_array(msgid, "latitudes")

        # Reshape arrays
        self.longitudes = longitudes.reshape(self.ni, self.nj, order='F')[:,0]
        self.latitudes = latitudes.reshape(self.ni, self.nj, order='F')[0,:]

        return {"lon": self.longitudes, "lat":self.latitudes}

    def read_values(self, msgid: int):
        """
        Read the data values from the ecCodes handle msgid
        and reshape to match the LonLat grid
        """
        # Read array
        values = ecc.codes_get_array(msgid, "values")

        # Reshape array
        values = values.reshape(self.ni, self.nj, order='F')
        return values

    def reshape_for_xarray(self, values):
        """
        Reshape the default values matrix to fit into the
        xarray DataArray shape.
        
        Input values matrix is expected to have shape (Ni x Nj)
        while output matrix is expected to have shape (1, 1, Nj, Ni)
        """
        values = values.transpose()
        return values.reshape(1, 1, self.nj, self.ni)

    def interp2lonlat(self, values, target_lon, target_lat):
        """
        Just placeholder, not implemented
        """
        # Revert coordinates in lat
        values = np.flip(values, axis=1)
        source_lon = self.longitudes
        source_lat = np.flip(self.latitudes)
        interpolated_values = lonlat2lonlat(
            values=values, source_lon=source_lon, source_lat=source_lat,
            target_lon=target_lon, target_lat=target_lat
        )
        return interpolated_values

    def interp2healpix(self, values, target_points):
        """
        This will be probably not needed as input data
        will be in HealPix
        """
        raise NotImplementedError("Interpolation features are not supported")


@dataclass
class HealpixGrid(Grid):

    Nside: int
    dims: T.ClassVar[T.List[str]] = ["ncells"]

    def read_coordinates(self):
        """
        Read the HealPix coordinates from the ecCodes handle msgid.
        """
        raise NotImplementedError("Reading HealPix gridded data is not supported")

    def read_values(self, msgid: int):
        """
        Read the data values from the ecCodes handle msgid
        and reshape to match the HealPix grid
        """
        raise NotImplementedError("Reading HealPix gridded data is not supported")
        values = ecc.codes_get_array(msgid, "values")
        return values

    def interp2lonlat(self, values, target_points):
        """
        Experimental approach on how to convert from
        Healpix to lonlat
        """
        raise NotImplementedError("Interpolation from HealPix grid is not supported")

    def interp2healpix(self, values, target_points):
        """
        Experimental approach on how to convert from
        HealPix to another HealPix
        """

