from typing import Dict
from gsv.engines.engine import Engine

class EarthkitFDBEngine(Engine):


    NAME = "earthkit-fdb"

    def __init__(self):
        import earthkit.data as ekd
        self.ekd = ekd
        self.datareader = None

    def __str__(self):
        return "<engine 'earthkit-fdb'>"

    def list_(self, request: Dict):
        raise NotImplementedError("List is not supported with Earthkit Engine")
        return self.fdb.list(request, duplicates=True, keys=True)

    def retrieve(self, request: Dict):  # ADD TYPE HINTS
        self.datareader = self.ekd.from_source("fdb", request=request).to_fieldlist()
        return self.datareader

    def close(self) -> None:
        pass

    def grib_dump(self, grib_filename: str) -> None:
        self.datareader.to_target("file", grib_filename)
