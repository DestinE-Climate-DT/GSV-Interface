from typing import BinaryIO


class MessageIterator():
    """
    This class provides a simple way to iterate over GRIB messages
    contained in a continous binary buffer. It works both
    with opened binary files or with pyfdb.DataRetriever

    Each step returns a full GRIB message in a raw bytes format.

    The offset stores the position of the beginning of the last read
    message.
    """

    def __init__(self, datareader: BinaryIO, max_trailing_bytes=100):
        self.datareader = datareader
        self.max_trailing_bytes = max_trailing_bytes
        self.offset = 0

    def __iter__(self):
        return self

    def __next__(self):
        self._check_message_available()
        total_length = self._read_total_length()
        message = bytes(self.datareader.read(total_length))
        self.offset = self.datareader.tell()

        return message

    def _check_message_available(self):
        """
        Check if the current offset corresponds
        to the beginning of a GRIB message.

        If end of stream is reached, the read method
        returns an empty bytestream and the iteration
        stops.

        In some GRIB files, some trailing bytes are appended
        after the final '7777'. To skip this bytes, bytes are
        skipped until the initial 'GRIB' word is found.
        """
        n_trials = 0

        while True:

            # Read first four bytes
            self.datareader.seek(self.offset)
            grib_init = self.datareader.read(4)

            if len(grib_init) < 4:  # End of byte stream
                raise StopIteration

            elif grib_init != b'GRIB':  # Skip trailing bytes after final '7777'
                self.offset += 1
                n_trials +=1

                # Abort if too many trials
                if n_trials > self.max_trailing_bytes:
                    raise Exception(
                        "Too many bytes between messages. " \
                        "GRIB file is probably not well formatted."
                        )

            else:  # Break loop when initial 'GRIb' is found
                break


    def _read_total_length(self) -> int:
        """
        Read the total lenght of a GRIB message looking for specific locations
        on the bytes stream.

        This method works for both GRIB1 and GRIB2.

        For GRIB1 the total length is encoded as a 3 byte integer
        (byteorder='big', unsigned) in the bytes at
        positions 5-7 (first byte=1).

        For GRIB2 the total length is encoded as a 8 byte integer
        (byteorder='big', unsigned) in the bytes at
        positions 9-16 (first byte=1).
        """
        # Ensure offset is on 5th byte of meesage
        self.datareader.seek(self.offset + 4)

        # Read total length (assuming GRIB1) and edition number 
        total_length = int.from_bytes(
            self.datareader.read(3), byteorder='big', signed=False
            )
        edition_number = int.from_bytes(
            self.datareader.read(1), byteorder='big', signed=False
            )

        # Check edition number and reset offset to beginning
        if edition_number == 1:
            self.datareader.seek(self.datareader.tell() - 8)

        elif edition_number == 2:
            total_length = int.from_bytes(
                self.datareader.read(8), byteorder='big', signed=False
                )
            self.datareader.seek(self.datareader.tell() - 16)

        return total_length

