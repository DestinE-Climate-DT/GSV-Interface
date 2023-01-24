from datetime import datetime
from typing import List, Dict, Tuple, Any

import numpy as np
import xarray as xr
import eccodes as ecc

from grids import Grid, LonLatGrid


grib_attributes = [
    "param",
    "shortName",
    "units",
    "name",
    "cfName",
    "cfVarName",
    "dataType",
    "missingValue",
    "numberOfPoints",
    "totalNumber",
    "typeOfLevel",
    "NV",
    "stepUnits",
    "stepType",
    "gridType",
    "gridDefinitionDescription"
]


def read_GRIB_attributes(msgid: int, attributes: List[str]) -> Dict[str, Any]:
    """
    Read the listed GRIB attributes from the ecCodes handle msgid.
    """
    attrs = {}
    for key in attributes:
        try:
            value = ecc.codes_get(msgid, key)
            attrs[f"GRIB_{key}"] = value
        except:
            pass

    return attrs


def read_input_grid(msgid: int) -> Grid:
    """
    Read from the ecCodes handle msgid to obtain
    the grid specifications if the message
    """
    grid_type = ecc.codes_get(msgid, "gridType")

    if grid_type == "regular_ll":
        ni = ecc.codes_get(msgid, "Ni")
        nj = ecc.codes_get(msgid, "Nj")
        grid = LonLatGrid(ni, nj)
    
    else:
        raise NotImplementedError("Only reading from regular lon/lat grid is supported")

    return grid


def read_datetime(msgid: int) -> datetime:
    """
    Read from the ecCOdes handle msgid the 
    date and time and return it as a Python
    datetime object
    """
    date_str = f"{ecc.codes_get(msgid, 'date'):08d}"
    time_str = f"{ecc.codes_get(msgid, 'time'):04d}"
    return datetime(
        year=int(date_str[0:4]), month=int(date_str[4:6]), day=int(date_str[6:8]),
        hour=int(time_str[0:2]), minute=int(time_str[2:4]), second=0
    )


def compute_interpolation(
    values: np.ndarray, source_grid: Grid, interpolate: Tuple[int]
    ) -> Tuple[Any]:
    """
    **Experimental**
    
    Compute the interpolation of the values form the source_grid
    to the output_grid defined in interpolate.

    Only interpolation to regular lonlat grid is supported
    """
    ni, nj = interpolate
    output_grid = LonLatGrid(ni, nj)
    spatial_coords = output_grid.compute_coordinates()
    values = source_grid.interp2lonlat(values, output_grid.longitudes, output_grid.latitudes)

    return values, output_grid, spatial_coords

    
def create_2d_array(message: bytes, interpolate=None):
    """
    Create a 2D xarray.DataArray with the information
    contained in the GRIB message
    """
    # Create ecCodes msgid
    msgid = ecc.codes_new_from_message(message)

    # Get variable name
    short_name = ecc.codes_get(msgid, "shortName")

    # Get input grid definition
    grid = read_input_grid(msgid)

    # Get values
    values = grid.read_values(msgid)

    # Get spatial coordinates and dims
    spatial_coords = grid.read_coordinates(msgid)

    # Read all GRIB attributes
    grib_attributes.extend(grid.ATTRIBUTES)
    attrs = read_GRIB_attributes(msgid, grib_attributes)

    # Interpolate if necessary
    if interpolate is not None:
        values, grid, spatial_coords = compute_interpolation(
            values=values, source_grid=grid, interpolate=interpolate
        )

    # Get time coordinate
    time = read_datetime(msgid)

    # Get vertical level
    level = ecc.codes_get(msgid, 'level')    

    # Create Xarray Metadata
    coords = {
        **spatial_coords,
        "height": [level],
        "time": [time]
    }
    dims = grid.dims

    # Reshape values for xarray
    values = grid.reshape_for_xarray(values)
    da = xr.DataArray(data=values, dims=dims, coords=coords, name=short_name ,attrs=attrs)    

    # Release handle
    ecc.codes_release(msgid)

    # Return DataArray
    return da
