from dataclasses import dataclass

from gsv.grids.vertical.level_reader import LevelReader


@dataclass
class SurfaceLevelReader(LevelReader):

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
