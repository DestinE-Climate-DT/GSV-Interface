from gsv.grids.vertical import PressureLevels, SurfaceLevels


def test_read_level_sfc(eccodes_msgid):
    levels = SurfaceLevels()
    level = levels.read_level(eccodes_msgid)
    assert level == 0

def test_read_level_pl(eccodes_msgid_pl):
    levels = PressureLevels()
    level = levels.read_level(eccodes_msgid_pl)
    assert level == 700

def test_read_vertical_cood_sfc(eccodes_msgid):
    levels = SurfaceLevels()
    coord = levels.read_vertical_coordinate(eccodes_msgid)
    assert coord.name == "level"
    assert coord.data == [0]
    assert coord.dims == {'level': 1}
    assert coord.attrs["standradr_name"] == "level"
    assert coord.attrs["units"] == "m"

def test_read_vertical_coord_pl(eccodes_msgid_pl):
    levels = PressureLevels()
    coord = levels.read_vertical_coordinate(eccodes_msgid_pl)
    assert coord.name == "level"
    assert coord.data == [700]
    assert coord.dims == {'level': 1}
    assert coord.attrs["standradr_name"] == "level"
    assert coord.attrs["units"] == "hPa"
