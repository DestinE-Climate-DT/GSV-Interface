import typing as T

import xarray as xr


def longitude_to_360(lon):
    return lon % 360.0

def longitude_to_180(lon):
    return (lon + 180.0) % 360 - 180.0

def lon_hemisphere(lon):
    if abs(lon - 180.0) < 1e-5:
        return True
    
    return longitude_to_180(lon) >= 0.0

def check_area(area: T.List[float]):
    north, west, south, east = area[0], area[1], area[2], area[3]
    assert north >= south  # A1
    # assert east > west  # A2
    assert north <= 90.0  # A4
    assert south >= -90.0  # A5
    assert west >= -180.0  # A6
    assert west <= 360.0
    assert east > -180.0
    assert east < 360.0  # A7

def render_area(area: T.List[float]):
    north, west, south, east = area[0], area[1], area[2], area[3]

    # Handle wrapping
    if west > east:
        if lon_hemisphere(west) == lon_hemisphere(east):
            raise Exception("Area cannot be selected")
        
        # West is positive.
        
        # Cases
        # Case 1, west on E(360) east on W -> West to 180. West is positive. East is positive
        # Case 2, west on W east on E(180) -> east to 360. West is positive. East is negative

        # Case 1
        if east >= 0.0:
            east = longitude_to_360(east)
        
        # Case 2
        else:
            west = longitude_to_180(west)

    # Handle overlapping
    if east - west > 360.0:
        east = west + 360.0

def apply_crop(da: xr.DataArray, area: T.List[float]):
    north, west, south, east = area[0], area[1], area[2], area[3]

    # Crop latitudes
    da = da.sel(lat=slice(north, south))

    # Crop longitudes
    if west >= 0.0:  # C1 or C2
        da = da.sel(lon=(da.lon >= west) & (da.lon <= east))
    
    else:
        # Roll
        da.coords['lon'] = (da.coords['lon'] + 180.0) % 360 - 180.0
        da = da.sortby(da.lon)

        # Crop
        da = da.sel(lon=(da.lon >= west) & (da.lon <= east))
    
    return da



def basic_crop(da:  xr.DataArray, area: T.List[float]):
    # Assumptions
    # A1. north > south
    # A2. east > west
    # A3. east - west < 360.0 (postprocessing)
    # A4. north < 90.0
    # A5. south > -90.0
    # A6. west > -180.0
    # A7. east < 360.0 

    # Data formats
    # F1. 360 -> Longitudes from 0.0 to 360.0
    # F2. 180 -> Longitudes from -180.0 to 180.0

    # CASES
    # C1. Area between 0.0 and 180.0 -> Both Formats are equivalent. Just crop should work
    # C2. Area between 0.0 and 360.0 (crosses antimeridian only) -> F1. is suitable. Just crop should work
    # C3. Area between -180.0 and 180.0 (crosses meridian only) -> F2. is suitable. First roll and then crop.
    # C4. Area between -180.0 and 360 (crosses both meridian and antimeridian). Not an easy solution. An option will be to change to a "odd" format from xlat to xlat+360, with xlat between -180 and 180

    # For this approach, let's cover Cases C1, C2 and C3
    check_area(area)
    area = render_area(area)
    da = apply_crop(da, area)
    return da