import numpy as np
import matplotlib.pyplot as plt
import xarray as xr
from scipy.interpolate import RegularGridInterpolator
from typing import Tuple


def get_lonlat_coordinates(ni: int, nj: int) -> Tuple[np.ndarray]:
    """
    Not used
    """
    longitudes = np.linspace(0.0, 360.0, ni, endpoint=False)
    latitudes = np.linspace(90.0, -90.0, nj)
    return longitudes, latitudes


def lonlat2lonlat(
    values, source_lon: np.ndarray, source_lat: np.ndarray,
    target_lon: np.ndarray, target_lat: np.ndarray
    ) -> np.ndarray:
    """
    Specific implementaiton to interpolate values
    from one lonlat grid to another lonlat grid, based
    on `scipy.interpolate.RegularGridInterpolator`.
    
    Values are expected in shape (len(source_lon), len(source_lat)).
    For the source lon and lat arrays, coordinates must
    be monotonically increasing.
    
    Values are returned in (len(target_lon), len(target_lat)) shape.
    """
    interp = RegularGridInterpolator(
        points=(source_lon, source_lat),
        values=values,
        bounds_error=False
        )
    # Get resolution
    target_ni = len(target_lon)
    target_nj = len(target_lat)

    # Compute target points in (NixNj, 2) shape
    meshgrid = np.meshgrid(target_lon, target_lat) 
    target_lon = meshgrid[0].flatten()
    target_lat = meshgrid[1].flatten()
    target_points = np.array([target_lon, target_lat]).transpose()
    
    # Calculate interpoalted values
    interpolated_values =  interp(target_points).reshape(target_ni, target_nj, order='F')
    return interpolated_values

def healpix2lonlat(values: np.ndarray, ni: int, nj: int) -> np.ndarray:
    """
    Take an array on a HealPix map and compute
    the bilinear interpolation using four nearest neighbours
    to a regular lonlat grid of size ni x nj
    """

    raise NotImplementedError("HealPix grid is not supported")
    # npix = len(values)
    # nside = int(np.sqrt(npix / 12.0))

    # longitudes = np.linspace(0.0, 360.0, ni, endpoint=False)
    # latitudes = np.linspace(90.0, -90.0, nj)


    # meshgrid = np.meshgrid(longitudes, latitudes)

    # longitudes = meshgrid[0].flatten()
    # latitudes = meshgrid[1].flatten()

    # interpolated_values = hp.pixelfunc.get_interp_val(values, longitudes, latitudes, lonlat=True)
    # interpolated_values = interpolated_values.reshape(ni, nj)


def remapbil(da: xr.DataArray, interpolate) -> xr.DataArray:
    """
    Missing docstrigs
    From healpix to lonlat, using healpy
    """
    import healpy as hp
    nlon, nlat = interpolate
    values = da.values

    unequal_longitudes = np.linspace(0.0, 360.0, nlon, endpoint=False)
    unequal_latitudes = np.linspace(90.0, -90.0, nlat)
    meshgrid = np.meshgrid(unequal_longitudes, unequal_latitudes)
    longitudes = meshgrid[0].flatten()
    latitudes = meshgrid[1].flatten()

    interpolated_values = hp.pixelfunc.get_interp_val(values, longitudes, latitudes, lonlat=True)
    interpolated_values = interpolated_values.transpose().reshape(1, 1, nlat, nlon)

    # Create new data Array
    height = da.height.values
    time = da.time.values

    print(height)
    print(time)

    coords = {
        "lon": unequal_longitudes,
        "lat": unequal_latitudes,
        "height": height,
        "time": time
    }
    dims = ["time", "height", "lat", "lon"]

    # Reshape values for xarray
    new_da = xr.DataArray(data=interpolated_values, dims=dims, coords=coords, name=da.standard_name ,attrs={})
    return new_da

