from dataclasses import dataclass

from gsv.grids.vertical.levels import Levels


@dataclass
class SurfaceLevels(Levels):

    def read_level(self, msgid):
        """
        Docstrings
        """
        return 0
    
    @property
    def units(self):
        """
        Docstrings
        """
        return "m"
