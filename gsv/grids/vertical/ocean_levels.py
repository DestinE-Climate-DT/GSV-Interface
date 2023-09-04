from dataclasses import dataclass

import eccodes as ecc

from gsv.grids.vertical.levels import Levels


@dataclass
class OceanLevels(Levels):

    def read_level(self, msgid):
        """
        Docstrings
        """
        print(
            "Decoding of NEMO ocean model levels into "
            "meters is not currently supported. Model level "
            "numbers will be used as vertical coordinates.")
        ecc.codes_get(msgid, "level")
    
    def units(self):
        """
        Docstrings
        """
        return "hPa"
