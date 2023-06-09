import pytest
import numpy as np

from gsv.decoder import decode_message
from gsv.grids import LonLatGrid
from gsv.exceptions import InvalidShapeError

def test_decode_message_without_grid(grib_message):
    da = decode_message(grib_message)
    assert da.name == "sst"
    assert set(da.coords) == {"lon", "lat", "time"}
    assert da.values.shape == (1, 91, 180)


def test_decode_message_correct_grid(grib_message):
    input_grid = LonLatGrid(180, 91)
    da = decode_message(grib_message, input_grid)
    assert da.name == "sst"
    assert set(da.coords) == {"lon", "lat", "time"}
    assert da.values.shape == (1, 91, 180)


def test_decode_message_incorrect_grid(grib_message):
    input_grid = LonLatGrid(5,5)
    with pytest.raises(InvalidShapeError):
        da = decode_message(grib_message, input_grid)


def test_decode_grid(grib_message):
    pass


def test_decode_invertlat(grib_message, grib_message_invertlat):
    da_right = decode_message(grib_message).values
    da_inverted = decode_message(grib_message_invertlat).values
    assert np.all(
        da_right[~np.isnan(da_right)] == da_inverted[~np.isnan(da_inverted)]
        )