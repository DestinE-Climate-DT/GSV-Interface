from gsv.exceptions import MaestroImportFailure


class MaestroIterator():
    """
    A class to iterate over GRIB messages in a list of Maestro CDOs.

    Both GRIB1 and GRIB2 standards are supported.

    Attributes:
    -----------
    cdos : list 
        Maestro CDOs list, one GRIB message per CDO
    max_trailing_bytes : int
        Maximum permitted empty bytes between messages.
    next_message_offset: int
        Offset in bytes of the next available message
    """

    def __init__(self, cdos: dict, max_trailing_bytes=100):
        """
        Parameters:
        -----------
        cdos : dict 
            Dict of Maestro CDOs, one GRIB message per CDO
        max_trailing_bytes : int, optional
            Maximum permitted empty bytes between messages.
            Default is 100
        """
        self.cdos = iter(cdos)
        self.max_trailing_bytes = max_trailing_bytes
        self.next_message_offset = 0

    def __iter__(self):
        return self

    def __next__(self):
        try:
            import maestro_core as M
        except:
            raise MaestroImportFailure()
        cdo = next(self.cdos)  # CDO dict is assumed immutable
        message = bytes(M.mstro_cdo_attribute_get(cdo, M.MSTRO_ATTR_CORE_CDO_RAW_PTR, None))
        if message[0:4] != b"GRIB":
            raise Exception("FIXME: GRIB messages starting with blank bytes, just borrow code from `message_iterator.py`")
        return message

