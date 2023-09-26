import typing as T

import xarray as xr

from gsv.area.utils import longitude_to_360, longitude_to_180, lon_hemisphere
from gsv.requests.checker import check_area
from gsv.exceptions import InvalidAreaError


def standardize_area(area: T.List[float]):
    """
    Convert the parsed boundaries to a common format:

    Longitudes are converted to either [0, 360) or [-180, 180) format
    in order to ensure `E` is greater or equal than `W`.

    Since areas crossing both the 0.0 and 180.0 longitude point are not
    allowed, `W<E` can only be possible if W and E fall on different
    hemispheres. Tihs condition can only happen in two cases:
     - Case 1: W is in (180, 360)  and `E` is in (0, 180). In this case,
       `W` is converted to [-180, 0) (by changing to [-180, 180) format).
    
     - Case 2: `W` is in [0,180] and `E` is in [-180, 0). In this case,
       `E` is converted to [180, 360) (by changing to [0, 360) format).
    """
    north, west, south, east = area

    # Remove overlapping areas (A3)
    if east - west > 360.0:
        west, east = 0.0, 360.0

    # Avoid big areas (pass to checker)
    if all([
            (east - west) % 360.0 > 180.0,
            lon_hemisphere(west) == lon_hemisphere(east)
        ]):
            raise InvalidAreaError(
                "Areas crossing both the 0 and 180 longitude points "
                "cannot be selected with `gsv`. Try asking global area."
            )

    # Ensure wrapping areas follow west < east
    if west > east:
        # if lon_hemisphere(west) == lon_hemisphere(east):
        #     raise InvalidAreaError("Area cannot be selected")

        # West is positive.
        

        # Case 1: 
        if east >= 0.0:
            west = longitude_to_180(west)
        
        # Case 2
        else:
            east = longitude_to_360(east)
    
    return [north, west, south, east]


def apply_crop(da: xr.DataArray, area: T.List[float]):
    north, west, south, east = standardize_area(area)

    # Crop latitudes
    da = da.sel(lat=(da.lat <= north) & (da.lat >= south))

    # Crop longitudes
    if west >= 0.0:  # C1 or C2

        # # Handle edge case, regions from (0< to 360.0)
        # if abs(east -360.0) < 1e-5 and west > 0.0:
        #     values = da.coords["lon"].values
        #     values[0] = values[0] + 360.0
        #     da.coords["lon"] = values
        #     da = da.sortby(da.lon)

        da = da.sel(lon=(da.lon >= west) & (da.lon <= east))
    
    else:
        # Roll
        da.coords['lon'] = (da.coords['lon'] + 180.0) % 360 - 180.0
        da = da.sortby(da.lon)

        # Crop
        da = da.sel(lon=(da.lon >= west) & (da.lon <= east))
    
    return da


def crop_area(da:  xr.DataArray, area: T.List[float]):
    check_area(area)
    area = standardize_area(area)
    da = apply_crop(da, area)
    return da