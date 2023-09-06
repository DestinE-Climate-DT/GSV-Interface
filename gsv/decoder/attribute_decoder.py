import typing as T

import eccodes as ecc

from gsv.grids import Grid


xarray_cf_attributes = {
    "long_name": "name",
    "units": "units",
    "standard_name": "cfName"
}

GRIB_attributes = [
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


def _read_xarray_cf_attributes(
        msgid: int, attributes: T.List[str]
        ) -> T.Dict[str, T.Any]:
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


def _read_GRIB_attributes(
        msgid: int, attributes: T.List[str]
        ) -> T.Dict[str, T.Any]:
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

def read_attributes(msgid: int, grid: Grid) -> T.Dict[str, T.Any]:
    """
    Docstrings
    """
    # Read xarray minimal CF attributes
    attrs = _read_xarray_cf_attributes(msgid, xarray_cf_attributes)

    # Read all GRIB attributes
    new_grib_attributes = GRIB_attributes.copy()
    new_grib_attributes.extend(grid.ATTRIBUTES)
    grib_attrs = _read_GRIB_attributes(msgid, new_grib_attributes)
    attrs = attrs | grib_attrs

    # Add custom attributes for GSV
    attrs["gridtype"] = grid.grid_type

    return attrs