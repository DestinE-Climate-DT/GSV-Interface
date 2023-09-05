from datetime import datetime, timedelta
from copy import copy
import typing as T
from typing import List, Dict, Any

import numpy as np
import xarray as xr
import eccodes as ecc

from gsv.grids import Grid, LonLatGrid, HealpixGrid, UnstructuredGrid
from gsv.grids.vertical import LevelReader, PressureLevelReader, SurfaceLevelReader, OceanLevelReader
from gsv.exceptions import InvalidSourceGridError, UnsupportedTypeOfLevelError


xarray_cf_attributes = {
    "long_name": "name",
    "units": "units",
    "standard_name": "cfName"
}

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

vertical_level_units = {
    "isobaricInhPa": "hPa",
    "surface": "m"
}


def _read_lonlat_grid(msgid: int) -> LonLatGrid:
    """
    Read the grid information of a global Regular LonLat grid.

    Global regular LonLat grid is defined by the number of points
    along lon (Ni) and along lat (Nj).

    Arguments:
    ----------
    msgid : int
        ecCodes message handle.

    Returns:
    --------
    LonLatGrid
        Object representation of the source LonLat grid.
    """
    ni = ecc.codes_get(msgid, "Ni")
    nj = ecc.codes_get(msgid, "Nj")
    return LonLatGrid(ni, nj)


def _read_healpix_grid(msgid: int) -> HealpixGrid:
    """
    Read the grid information of a HEALPix grid.

    HEALPix grid is defined by the Nside parameter (number of pixels
    in a side of one of the 12 primitive pixels), and ordering 
    (ordering scheme for the pixels).

    Arguments:
    ----------
    msgid : int
        ecCodes message handle.

    Returns:
    --------
    HealpixGrid
        Object representation of the source HERALPix grid.
    """
    nside = ecc.codes_get(msgid, "Nside")
    nest = ecc.codes_get(msgid, "ordering")
    return HealpixGrid(nside, nest)


def _read_unstructured_grid(msgid: int) -> UnstructuredGrid:
    """
    Read the grid information of a unstructured grid.

    Cell coordinates and bounds for supported unstructured grids
    must be precalculated and stored in netCDF files,

    Arguments:
    ----------
    msgid : int
        ecCodes message handle.

    Returns:
    --------
    UnstructuredGrid
        Object representation of the source unstructured grid.
    """
    grid_name = ecc.codes_get(msgid, "gridName")
    grid_type = ecc.codes_get(msgid, "gridType")
    return UnstructuredGrid(grid_name, grid_type)

def _get_grid_reader(msgid: int) -> T.Callable:
    """
    Get the specific implementation of the grid reader function.

    Implementation depends on the grid type which can be either
    regular_ll (Regualr LonLat grid) or healpix (HEALPix grid).

    Arguments:
    ----------
    msgid : int
        ecCodes message handle.

    Returns:
    --------
    Callable
        Function with specific implementation for grid reader.
    """
    grid_type = ecc.codes_get(msgid, "gridType")
    if grid_type == "regular_ll":
        return _read_lonlat_grid
    elif grid_type == "healpix":
        raise NotImplementedError(
            "Decoding GRIB messages in HEALPix grid is not supported yet."
        )
        return _read_healpix_grid
    elif grid_type == "reduced_gg" or grid_type == "unstructured_grid":
        return _read_unstructured_grid
    else:
        raise InvalidSourceGridError(grid_type)

def _get_level_reader(msgid: int):
    """
    Docstrings
    """
    type_of_level = ecc.codes_get(msgid, "typeOfLevel")
    if type_of_level == "isobaricInhPa":
        return PressureLevelReader
    elif type_of_level == "surface" or type_of_level == "oceanSurface":
        return SurfaceLevelReader
    elif type_of_level == "oceanModelLayer":
        return OceanLevelReader

def read_grid(msgid: int) -> Grid:
    """
    Read the Grid definition from the ecCodes handle.

    A specific implementation of grid_reader is used, depending on
    the type of grid (regular lonlat, HEALPix or unstructured)
    """
    grid_reader = _get_grid_reader(msgid)
    return grid_reader(msgid)

def read_levels(msgid: int) -> LevelReader:
    """
    Docstrings
    """
    level_reader = _get_level_reader(msgid)
    return level_reader()


def read_xarray_cf_attributes(msgid: int, attributes: List[str]) -> Dict[str, Any]:
    """
    Docstrings
    """
    attrs = {}
    for xarray_key, grib_key in attributes.items():
        try:
            value = ecc.codes_get(msgid, grib_key)
            attrs[xarray_key] = value
        except:
            pass

    return attrs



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
    year = int(ecc.codes_get(msgid, 'year'))
    month = int(ecc.codes_get(msgid, 'month'))
    day = int(ecc.codes_get(msgid, 'day'))
    hour = int(ecc.codes_get(msgid, 'hour'))
    minute = int(ecc.codes_get(msgid, 'minute'))
    second = int(ecc.codes_get(msgid, 'second'))
    ecc.codes_set(msgid, 'stepUnits', 'h')
    step = int(ecc.codes_get(msgid, 'step'))
    step_units = ecc.codes_get(msgid, 'stepUnits')

    start_date = datetime(
        year=year, month=month, day=day, hour=hour, minute=minute, second=second
    )
    return start_date + timedelta(hours=step)

def decode_grid(message: bytes):
    """
    Docstrings
    """
    msgid = ecc.codes_new_from_message(message)
    grid = read_grid(msgid)
    ecc.codes_release(msgid)
    return grid

def decode_levels(message: bytes):
    """
    Docstrings
    """
    msgid = ecc.codes_new_from_message(message)
    levels = read_levels(msgid)
    ecc.codes_release(msgid)
    return levels

def decode_message(message: bytes, grid: T.Optional[Grid]=None, levels: T.Optional[LevelReader]=None):
    """
    Decode GRIB message into xarray.DataArray.

    The GRIB message is decoded using ecCodes.

    The resulting xarray contains dimensions:
    ["level", "time", **spatial_coords] where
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

    # Get grid and levels if not provided
    if grid is None:
        grid = read_grid(msgid)

    if levels is None:
        levels = read_levels(msgid)

    # Get values
    values = grid.read_values(msgid)

    # Mask values
    missing_value = ecc.codes_get(msgid, "missingValue")
    values = np.ma.masked_where(values==float(missing_value), values)

    # Get spatial coordinates and dims
    spatial_coords = grid.coords

    # Read xarray minimal CF attributes
    attrs = read_xarray_cf_attributes(msgid, xarray_cf_attributes)

    # Read all GRIB attributes
    new_grib_attributes = grib_attributes.copy()
    new_grib_attributes.extend(grid.ATTRIBUTES)
    grib_attrs = read_GRIB_attributes(msgid, new_grib_attributes)
    attrs = attrs | grib_attrs

    # Add custom attributes for GSV
    attrs["gridtype"] = grid.grid_type

    # Get time coordinate
    time = read_datetime(msgid)

    # Get vertical level
    level = levels.read_vertical_coordinate(msgid)

    # Create Xarray Metadata
    coords = {
        "time": [time],
        "level": level,
        **spatial_coords
    }
    dims = grid.dims

    # Reshape values for xarray
    values = grid.reshape_for_xarray(values)
    da = xr.DataArray(
        data=values, dims=dims, coords=coords, name=short_name ,attrs=attrs
        )    

    # Flatten if variable is 2D
    if isinstance(levels, SurfaceLevelReader):
        da = da.isel(level=0).drop_vars("level")

    # Release handle
    ecc.codes_release(msgid)

    # Return DataArray
    return da
