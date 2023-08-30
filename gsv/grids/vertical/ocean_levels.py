import eccodes as ecc

from gsv.grids.vertical.levels import Levels


class OceanLevels(Levels):

    def read_level(self, msgid):
        """
        Docstrings
        """
        ecc.codes_get(msgid, "level")
    
    def units(self):
        """
        Docstrings
        """
        return "hPa"
