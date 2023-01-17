from datetime import datetime
from typing import List, Dict, Any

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
    """
    attrs = {}
    for key in attributes:
        try:
            value = ecc.codes_get(msgid, key)
            attrs[f"GRIB_{key}"] = value
        except:
            pass

    return attrs

def get_input_grid(msgid: int) -> Grid:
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


def get_datetime(date: str, time: str) -> datetime:
    """
    Convert a formatted date and time pair to
    a Python datetime object
    """
    dt = datetime(
        year=int(date[0:4]), month=int(date[4:6]), day=int(date[6:8]),
        hour=int(time[0:2]), minute=int(time[2:4]), second=0
    )

    return dt


def create_2d_array(message: bytes):
    """
    Create a 2D xarray.DataArray with the information
    contained in the GRIB message
    """
    # Create ecCodes msgid
    msgid = ecc.codes_new_from_message(message)

    # Get parameter number
    short_name = ecc.codes_get(msgid, "shortName")

    # Get input grid definition
    grid = get_input_grid(msgid)

    # Get values
    values = grid.read_values(msgid)

    # Get spatial coordinates and dims
    spatial_coords = grid.read_coordinates(msgid)
    dims = grid.dims

    # Get time coordinate
    date_str = f"{ecc.codes_get(msgid, 'date'):08d}"
    time_str = f"{ecc.codes_get(msgid, 'time'):04d}"
    datetime = get_datetime(date_str, time_str)

    # Get vertical level
    level = ecc.codes_get(msgid, 'levelist')

    # Append grid-specific GRIB attributes
    grib_attributes.extend(grid.ATTRIBUTES)
    

    # Create 2D xarray.DataArray
    coords = {
        **spatial_coords,
        "level": [level],
        "datetime": [datetime]
}
    dims.extend(["level", "time"])
    attrs = read_GRIB_attributes(msgid, grib_attributes)


    da = xr.DataArray(data=values, dims=["lon", "lat", "level", "datetime"], coords=coords, name=short_name ,attrs=attrs)    

    # Release handle
    ecc.codes_release(msgid)

    # Return DataArray
    return da
