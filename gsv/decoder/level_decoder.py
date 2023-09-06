import typing as T

import eccodes as ecc

from gsv.grids.vertical import (
    LevelReader, PressureLevelReader, SurfaceLevelReader, OceanLevelReader
)


def get_level_reader(msgid: int) -> LevelReader:
    """
    Docstrings
    """
    type_of_level = ecc.codes_get(msgid, "typeOfLevel")
    if type_of_level == "isobaricInhPa":
        return PressureLevelReader()
    elif type_of_level == "surface" or type_of_level == "oceanSurface":
        return SurfaceLevelReader()
    elif type_of_level == "oceanModelLayer":
        return OceanLevelReader()


def decode_level_reader(message: bytes) -> LevelReader:
    """
    Docstrings
    """
    msgid = ecc.codes_new_from_message(message)
    level_reader = get_level_reader(msgid)
    ecc.codes_release(msgid)
    return level_reader