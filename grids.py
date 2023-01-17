from abc import ABC, abstractmethod
from dataclasses import dataclass
from scipy import interpolate
import typing as T

import numpy as np
import eccodes as ecc


@dataclass
class Grid(ABC):

    @abstractmethod
    def get_coordinates(self):
        pass

    def get_values(self):
        pass


@dataclass
class LonLatGrid(Grid):

    ni: int
    nj: int
    longitudes: T.Optional[np.array] = None
    latitudes: T.Optional[np.array] = None
    dims: T.ClassVar[T.List[str]] = ["lon", "lat"]

    def get_dims(self):
        return self.dims

    def get_coordinates(self, msgid):
        # Read arrays
        longitudes = ecc.codes_get_array(msgid, "longitudes")
        latitudes = ecc.codes_get_array(msgid, "latitudes")

        # Reshape arrays
        self.longitudes = longitudes.reshape(self.ni, self.nj, order='F')[:,0]
        self.latitudes = latitudes.reshape(self.ni, self.nj, order='F')[0,:]

        return {"lon": self.longitudes, "lat":self.latitudes}

    def get_values(self, msgid):
        # Read array
        values = ecc.codes_get_array(msgid, "values")

        # Reshape array
        values = values.reshape(self.ni, self.nj, 1, 1, order='F')
        return values

    def interp2lonlat(self, values, target_points):
        """
        Just placeholder 
        """
        raise NotImplementedError("Interpolation features are not supported")
        interp = interpolate.RegularGridInterpolator(
            points=(self.longitudes, self.latitudes),
            values=values)
        return interp(target_points)

    def interp2healpix(self, values, target_points):
        """
        This will be probably not needed as input data
        will be HealPix
        """
        raise NotImplementedError("Interpolation features are not supported")


@dataclass
class HealpixGrid(Grid):

    Nside: int
    dims: T.ClassVar[T.List[str]] = ["ncells"]

    def get_coordinates(self):
        raise NotImplementedError("Reading HealPix gridded data is not supported")

    def get_values(self, msgid):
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

