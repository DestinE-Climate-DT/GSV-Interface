from abc import ABC, abstractmethod
from dataclasses import dataclass
import typing as T

import numpy as np
import xarray as xr


@dataclass
class Levels(ABC):


    @abstractmethod
    def read_level(self):
        """
        Docstrngs
        """
    
    @property
    @abstractmethod
    def units(self):
        """
        Docstrings
        """
    
    def read_vertical_coordinate(self, msgid):
        """
        Docstrings
        """
        level = self.read_level(msgid)
        units = self.units

        return xr.DataArray(
        data=[level], dims={'level': 1},
        attrs={
            "standard_name": "level",
            "units": units
        },
        name="level"
    )

