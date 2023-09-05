import pytest
import numpy as np

from gsv.decoder import (decode_message, _read_lonlat_grid,
                        _read_unstructured_grid, _get_grid_reader,
                        read_grid, _get_level_reader, read_levels,
                        decode_levels
)
from gsv.grids import LonLatGrid, UnstructuredGrid
from gsv.grids.vertical import PressureLevelReader, SurfaceLevelReader, OceanLevelReader
from gsv.exceptions import InvalidShapeError


def test_decode_message_without_grid(grib_message):
    da = decode_message(grib_message)
    assert da.name == "sst"
    assert set(da.coords) == {"lon", "lat", "time"}
    assert da.values.shape == (1, 91, 180)
    assert "standard_name" in da.attrs
    assert "long_name" in da.attrs
    assert "units" in da.attrs


def test_decode_message_lonlat_grid(grib_message):
    input_grid = LonLatGrid(180, 91)
    da = decode_message(grib_message, input_grid)
    assert da.name == "sst"
    assert set(da.coords) == {"lon", "lat", "time"}
    assert da.values.shape == (1, 91, 180)
    assert "standard_name" in da.attrs
    assert "long_name" in da.attrs
    assert "units" in da.attrs


def test_decode_message_tco_grid(grib_message_tco399):
    input_grid = UnstructuredGrid("O400", "reduced_gg")
    da = decode_message(grib_message_tco399, input_grid)
    assert da.name == "ssrdc"
    assert set(da.coords) == {"lon", "lat", "time"}
    assert da.values.shape == (1, 4*400*(400+9))
    assert "standard_name" in da.attrs
    assert "long_name" in da.attrs
    assert "units" in da.attrs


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

def test_read_lonlat_grid(eccodes_msgid):
    grid = _read_lonlat_grid(eccodes_msgid)
    assert grid == LonLatGrid(180, 91)

def test_read_tco_grid(eccodes_msgid_tco399):
    grid = _read_unstructured_grid(eccodes_msgid_tco399)
    assert grid == UnstructuredGrid("O400", "reduced_gg")

def test_get_grid_reader_lonlat(eccodes_msgid):
    reader = _get_grid_reader(eccodes_msgid)
    assert reader == _read_lonlat_grid

def test_get_grid_reader_tco399(eccodes_msgid_tco399):
    reader = _get_grid_reader(eccodes_msgid_tco399)
    assert reader == _read_unstructured_grid

def test_read_grid(eccodes_msgid, eccodes_msgid_tco399):
    msgids = [eccodes_msgid, eccodes_msgid_tco399]
    expected_grids = [LonLatGrid(180, 91), UnstructuredGrid("O400", "reduced_gg")]
    for msgid, expected_grid in zip(msgids, expected_grids):
        grid = read_grid(msgid)
        assert grid == expected_grid

def test_get_level_reader_pl(eccodes_msgid_pl):
    levels = _get_level_reader(eccodes_msgid_pl)
    assert levels == PressureLevelReader

def test_get_level_reader_sfc(eccodes_msgid):
    levels = _get_level_reader(eccodes_msgid)
    assert levels == SurfaceLevelReader

def test_get_level_reader_03d(eccodes_msgid_o3d):
    levels = _get_level_reader(eccodes_msgid_o3d)
    assert levels == OceanLevelReader

def test_read_levels(eccodes_msgid, eccodes_msgid_pl, eccodes_msgid_o3d):
    msgids = [eccodes_msgid, eccodes_msgid_pl, eccodes_msgid_o3d]
    expected_levels = [SurfaceLevelReader, PressureLevelReader, OceanLevelReader]
    for msgid, levels in zip(msgids, expected_levels):
        assert isinstance(read_levels(msgid), levels)

def test_decode_levels_sfc(grib_message):
    levels = decode_levels(grib_message)
    assert isinstance(levels, SurfaceLevelReader)

def test_decode_levels_pl(grib_message_pl):
    levels = decode_levels(grib_message_pl)
    assert isinstance(levels, PressureLevelReader)

def test_decode_levels_o3d(grib_message_o3d):
    levels = decode_levels(grib_message_o3d)
    assert isinstance(levels, OceanLevelReader)