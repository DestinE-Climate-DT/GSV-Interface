import pytest
import numpy as np

from gsv.decoder import decode_message
from gsv.grids import LonLatGrid, UnstructuredGrid
from gsv.exceptions import InvalidShapeError


def test_decode_message_without_grid(grib_message):
    da = decode_message(grib_message)
    assert da.name == "sst"
    assert set(da.coords) == {"lon", "lat", "time"}
    assert da.values.shape == (1, 91, 180)


def test_decode_message_lonlat_grid(grib_message):
    input_grid = LonLatGrid(180, 91)
    da = decode_message(grib_message, input_grid)
    assert da.name == "sst"
    assert set(da.coords) == {"lon", "lat", "time"}
    assert da.values.shape == (1, 91, 180)


def test_decode_message_tco_grid(grib_message_tco399):
    input_grid = UnstructuredGrid("O400", "reduced_gg")
    da = decode_message(grib_message_tco399, input_grid)
    assert da.name == "ssrdc"
    assert set(da.coords) == {"lon", "lat", "time"}
    assert da.values.shape == (1, 4*400*(400+9))


def test_decode_message_incorrect_grid(grib_message):
    input_grid = LonLatGrid(5,5)
    with pytest.raises(InvalidShapeError):
        da = decode_message(grib_message, input_grid)


def test_decode_grid_lonlat(grib_message):
    da = decode_message(grib_message)
    assert da.name == "sst"
    assert set(da.coords) == {"lon", "lat", "time"}
    assert da.values.shape == (1, 91, 180)


def test_decode_grid_tco(grib_message_tco399):
    da = decode_message(grib_message_tco399)
    assert da.name == "ssrdc"
    assert set(da.coords) == {"lon", "lat", "time"}
    assert da.values.shape == (1, 4*400*(400+9))


def test_decode_invertlat(grib_message, grib_message_invertlat):
    da_right = decode_message(grib_message).values
    da_inverted = decode_message(grib_message_invertlat).values
    assert np.all(
        da_right[~np.isnan(da_right)] == da_inverted[~np.isnan(da_inverted)]
        )