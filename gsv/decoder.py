from datetime import datetime
from typing import List, Dict, Any

import numpy as np
import xarray as xr
import eccodes as ecc

from gsv.grids import Grid, LonLatGrid, HealpixGrid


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
""


def read_grid(msgid: int) -> Grid:
    """
    Docstrings
    """
    gridType = ecc.codes_get(msgid, "gridType")
    if gridType == "regular_ll":
        ni = ecc.codes_get(msgid, "Ni")
        nj = ecc.codes_get(msgid, "Nj")
        return LonLatGrid(ni, nj)
    elif gridType == "hp":
        raise NotImplementedError("Automatic detection of HEALPix grid is not supported")
        nside = ecc.codes_get(msgid, "Nside")
        nest = ecc.codes_get(msgid, "ordering")
        return HealpixGrid(nside, nest)
    else:
        raise Exception("Invalid Grid. It must be regular_ll or HEALPix")

def read_GRIB_attributes(msgid: int, attributes: List[str]) -> Dict[str, Any]:
    """
    Read the listed GRIB attributes from the ecCodes handle msgid.

    Arguments:
    ----------
    msgid : int
        ecCodes message handle.
    attributes : list[str]
        List of GRIB keys to read from message.

    Returns:
    --------
    dict[str, Any]
        Mapping of GRIB keys with the corresponding values.
    """
    attrs = {}
    for key in attributes:
        try:
            value = ecc.codes_get(msgid, key)
            attrs[f"GRIB_{key}"] = value
        except:
            pass

    return attrs


def read_datetime(msgid: int) -> datetime:
    """
    Read date and time from GRIB message.


    Arguments:
    ----------
    msgid : int
        ecCodes message handle.

    Returns:
    --------
    datetime
        Date and time of the GRIB message in Python datetime format.
    """
    date_str = f"{ecc.codes_get(msgid, 'date'):08d}"
    time_str = f"{ecc.codes_get(msgid, 'time'):04d}"
    return datetime(
        year=int(date_str[0:4]), month=int(date_str[4:6]), 
        day=int(date_str[6:8]), hour=int(time_str[0:2]), 
        minute=int(time_str[2:4]), second=0
    )

def decode_grid(message: bytes):
    """
    Docstrings
    """
    msgid = ecc.codes_new_from_message(message)
    grid = read_grid(msgid)
    ecc.codes_release(msgid)
    return grid

def decode_message(message: bytes, grid: Grid):
    """
    Decode GRIB message into xarray.DataArray.

    The GRIB message is decoded using ecCodes.

    The resulting xarray contains dimensions:
    ["height", "time", **spatial_coords] where
    the spatial_coords depend on the specific
    grid.

    Arguments:
    ----------
    message : bytes
        Full GRIB message to decode.
    grid : gsv.Grid
        A gsv.Grid object representing the source grid.

    Returns:
    --------
    xr.DataArray:
        Decoded data from GRIB turned into a xarray format DataArray.
    """
    # Create ecCodes msgid
    msgid = ecc.codes_new_from_message(message)

    # Get variable name
    short_name = ecc.codes_get(msgid, "shortName")

    # Get values
    values = grid.read_values(msgid)

    # Mask values
    missing_value = ecc.codes_get(msgid, "missingValue")
    values = np.ma.masked_where(values==float(missing_value), values)

    # Get spatial coordinates and dims
    spatial_coords = grid.coords

    # Read all GRIB attributes
    grib_attributes.extend(grid.ATTRIBUTES)
    attrs = read_GRIB_attributes(msgid, grib_attributes)
    attrs["gridtype"] = grid.grid_type

    # Get time coordinate
    time = read_datetime(msgid)

    # Get vertical level
    level = ecc.codes_get(msgid, "level")

    # Create Xarray Metadata
    coords = {
        "time": [time],
        "height": [level],
        **spatial_coords
    }
    dims = grid.dims

    # Reshape values for xarray
    values = grid.reshape_for_xarray(values)
    da = xr.DataArray(
        data=values, dims=dims, coords=coords, name=short_name ,attrs=attrs
        )    

    # Flatten if variable is 2D
    if ecc.codes_get(msgid, "levtype") == "sfc":
        da = da.isel(height=0).drop_vars("height")

    # Release handle
    ecc.codes_release(msgid)

    # Return DataArray
    return da
