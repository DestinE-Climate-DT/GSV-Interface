from datetime import datetime
from typing import List, Dict, Tuple, Any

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


def read_datetime(msgid: int) -> datetime:
    """
    Read from the ecCOdes handle msgid the 
    date and time and return it as a Python
    datetime object
    """
    date_str = f"{ecc.codes_get(msgid, 'date'):08d}"
    time_str = f"{ecc.codes_get(msgid, 'time'):04d}"
    return datetime(
        year=int(date_str[0:4]), month=int(date_str[4:6]), 
        day=int(date_str[6:8]), hour=int(time_str[0:2]), 
        minute=int(time_str[2:4]), second=0
    )

    
def decode_message(message: bytes, grid: Grid):
    """
    Create an xarray.DataArray with the information
    contained in the GRIB message.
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
    da = xr.DataArray(
        data=values, dims=dims, coords=coords, name=short_name ,attrs=attrs
        )    

    # Release handle
    ecc.codes_release(msgid)

    # Return DataArray
    return da
