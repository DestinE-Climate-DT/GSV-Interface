from dataclasses import dataclass

import eccodes as ecc

from gsv.grids.vertical.levels import Levels


@dataclass
class PressureLevels(Levels):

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
