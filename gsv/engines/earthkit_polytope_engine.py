from typing import Dict

from gsv.engines.engine import Engine
from gsv.exceptions import UnknownDatabridgeError

class EarthkitPolytopeEngine(Engine):
    # TODO: A lot of Code Duplication with PolytopeEngine


    NAME = "earthkit-polytope"
    DATABRIDGES = {
        "leonardo": "polytope.leonardo.apps.dte.destination-earth.eu",
        "lumi": "polytope.lumi.apps.dte.destination-earth.eu",
        "mn5": "polytope.mn5.apps.dte.destination-earth.eu"
    }

    def __init__(self, databridge: str = "lumi"):
        import earthkit.data as ekd
        self.ekd = ekd

        # Validate databridge input
        self.validate_databridge_input(databridge)
        self.databridge = databridge.lower()
        self.address = self.get_databridge_address(databridge)

        # Initialize empty FieldList
        self.datareader = None
        

    def __str__(self):
        return "<engine 'earthkit-polytope'>"

    @classmethod
    def validate_databridge_input(cls, databridge) -> str:
        if databridge.lower() not in cls.DATABRIDGES:
            raise UnknownDatabridgeError(
                databridge=databridge,
                message=f"Unknown databridge: {databridge}. Possible "
                        f"values are {', '.join(cls.DATABRIDGES.keys())}."
            )

    @classmethod
    def get_databridge_address(cls, databridge: str) -> str:
        return cls.DATABRIDGES[databridge.lower()]

    def list_(self, request: Dict):
        raise NotImplementedError("List is not supported with Earthkit Engine")
        return self.fdb.list(request, duplicates=True, keys=True)

    def retrieve(self, request: Dict):  # ADD TYPE HINTS
        self.datareader = self.ekd.from_source(
            "polytope",
            "destination-earth",
            request=request,
            address=self.address
            ).to_fieldlist()
        return self.datareader

    def close(self) -> None:
        pass

    def grib_dump(self, grib_filename: str) -> None:
        self.datareader.to_target("file", grib_filename)
