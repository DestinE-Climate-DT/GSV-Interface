from abc import ABC, abstractmethod
from dataclasses import dataclass
from scipy import interpolate
import typing as T

import numpy as np
import eccodes as ecc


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
    dims: T.ClassVar[T.List[str]] = ["lon", "lat"]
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

        For convenience, values is reshaped to an array of
        shape (1, 1, Nj, Ni). This makes plotting features
        in xarray easier.
        """
        # Read array
        values = ecc.codes_get_array(msgid, "values")

        # Reshape array
        values = values.reshape(1, 1, self.nj, self.ni, order='C')
        return values

    def interp2lonlat(self, values, target_points):
        """
        Just placeholder, not implemented
        """
        source_lon = self.longitudes
        source_lat = self.latitudes
        interp = interpolate.RegularGridInterpolator(
            points=(self.longitudes, self.latitudes),
            values=values)
        return interp(target_points)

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

