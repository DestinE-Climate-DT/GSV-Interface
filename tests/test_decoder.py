import eccodes as ecc

from gsv.decoder import decode_message
from gsv.grids import LonLatGrid


def test_decode_message():
    input_grid = LonLatGrid(180, 91)
    filename = "tfiles/sst_small.grb"
    with open(filename, 'rb') as f:
        msgid = ecc.codes_new_from_file(f, 0)
        msg = ecc.codes_get_message(msgid)
        da = decode_message(msg, input_grid)
        assert da.name == "sst"
        assert set(da.coords) == {"lon", "lat", "time", "height"}
        assert da.values.shape == (1, 1, 91, 180)
