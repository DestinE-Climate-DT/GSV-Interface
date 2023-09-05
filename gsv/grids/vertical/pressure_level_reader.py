from dataclasses import dataclass

import eccodes as ecc

from gsv.grids.vertical.level_reader import LevelReader


@dataclass
class PressureLevelReader(LevelReader):

    def read_level(self, msgid):
        """
        Docstrings
        """
        return ecc.codes_get(msgid, "level")
    
    @property
    def units(self):
        """
        Docstrings
        """
        return "hPa"
