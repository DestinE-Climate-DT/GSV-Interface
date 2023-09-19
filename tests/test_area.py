import pytest


from gsv.area import crop_area
def test_crop_area_east(ds_r180x91):
    area = [90.0, 10.0, -90.0, 40.0]
    ds = crop_area(ds_r180x91, area)
    assert ds.coords["lon"].values[0] == 10.0
    assert ds.coords["lon"].values[-1] == 40.0

def test_crop_area_east_limits(ds_r180x91):
    area = [90.0, 0.0, -90.0, 180.0]
    ds = crop_area(ds_r180x91, area)
    assert ds.coords["lon"].values[0] == 0.0
    assert ds.coords["lon"].values[-1] == 180.0

def test_crop_area_west_360(ds_r180x91):
    area = [90.0, 270.0, -90.0, 330.0]
    ds = crop_area(ds_r180x91, area)
    assert ds.coords["lon"].values[0] == 270.0
    assert ds.coords["lon"].values[-1] == 330.0

def test_crop_area_west_360_limits(ds_r180x91):
    # WARNING 360.0 cannot be generated. Should we take 0.0?
    area = [90.0, 180.0, -90.0, 360.0]
    ds = crop_area(ds_r180x91, area)
    assert ds.coords["lon"].values[0] == 180.0
    assert ds.coords["lon"].values[-1] == 358.0

def test_crop_area_west_180(ds_r180x91):
    area = [90.0, -90.0, -90.0, -30.0]
    ds = crop_area(ds_r180x91, area)
    assert ds.coords["lon"].values[0] == -90.0
    assert ds.coords["lon"].values[-1] == -30.0

def test_crop_area_west_180_limits(ds_r180x91):
    area = [90.0, -180.0, -90.0, 0.0]
    ds = crop_area(ds_r180x91, area)
    assert ds.coords["lon"].values[0] == -180.0
    assert ds.coords["lon"].values[-1] == 0.0

def test_crop_area_west_to_east(ds_r180x91):
    area = [90.0, -90.0, -90.0, 90.0]
    ds = crop_area(ds_r180x91, area)
    assert ds.coords["lon"].values[0] == -90.0
    assert ds.coords["lon"].values[-1] == 90.0

def test_crop_area_west_to_east_limits(ds_r180x91):
    area = [90.0, -180.0, -90.0, 180.0]
    ds = crop_area(ds_r180x91, area)
    assert ds.coords["lon"].values[0] == -180.0
    assert ds.coords["lon"].values[-1] == 178.0

def test_crop_area_east_to_west(ds_r180x91):
    area = [90, 90.0, -90, 270.0]
    ds = crop_area(ds_r180x91, area)
    assert ds.coords["lon"].values[0] == 90.0
    assert ds.coords["lon"].values[-1] == 270.0

def test_crop_area_east_to_west_limits(ds_r180x91):
    area = [90.0, 0.0, -90.0, 360.0]
    ds = crop_area(ds_r180x91, area)
    assert ds.coords["lon"].values[0] == 0.0
    assert ds.coords["lon"].values[-1] == 358.0

def test_crop_area_west_to_east_wrap(ds_r180x91):
    area = [90.0, 90.0, -90.0, -90.0]
    ds = crop_area(ds_r180x91, area)
    assert ds.coords["lon"].values[0] == 90.0
    assert ds.coords["lon"].values[-1] == 270.0

def test_crop_area_west_to_east_wrap_limits(ds_r180x91):
    pass
    # WARNING what about (0.0, -180.0) or (180.0, 0.0)??
    # WARNING what about (360.0, 0.0) or (180.0, -180.0)

def test_crop_area_east_to_west_wrap(ds_r180x91):
    area = [90.0, 270.0, -90.0, 90.0]
    ds = crop_area(ds_r180x91, area)
    assert ds.coords["lon"].values[0] == -90.0
    assert ds.coords["lon"].values[-1] == 90.0

def test_crop_area_east_to_west(ds_r180x91):
    pass 
