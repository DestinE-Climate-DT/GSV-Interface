import numpy as np

from gsv.grids import LonLatGrid, HealpixGrid


lonlat_grid = LonLatGrid(10, 10)
healpix_grid = HealpixGrid(4, False)


def test_grid_id_lonlat():
    assert lonlat_grid.grid_id == "r10x10"


def test_grid_id_healpix():
    assert healpix_grid.grid_id == "hp4"


def test_npix_lonlat():
    assert lonlat_grid.npix == 10 * 10


def test_npix_healpix():
    assert healpix_grid.npix == 12 * 4 ** 2


def test_coords_lonlat():
    coords = lonlat_grid.coords
    assert coords.keys() == {"lon", "lat"}
    assert np.array_equal(coords["lon"].data, np.linspace(0.0, 360.0, 10, endpoint=False))
    assert np.array_equal(coords["lat"].data, np.linspace(90.0, -90, 10))
    

def test_coords_healpix():
    coords = healpix_grid.coords
    assert coords.keys() == {"lon", "lat", "lon_bounds", "lat_bounds"}
    assert len(coords["lon"]) == 12 * 4 ** 2
    assert len(coords["lat"]) == 12 * 4 ** 2
    assert coords["lon_bounds"].shape == (12*4**2, 4)
    assert coords["lat_bounds"].shape == (12*4**2, 4)


def test_reshape_lonloat():
    values = np.arange(100).reshape(10, 10)
    reshaped_values = lonlat_grid.reshape_for_xarray(values)
    assert reshaped_values.shape == (1, 1, 10, 10)
    assert np.array_equal(reshaped_values[0, 0, :, 0], np.arange(10))


def test_reshape_healpix():
    values = np.arange(12*4**2)
    reshaped_values = healpix_grid.reshape_for_xarray(values)
    assert reshaped_values.shape == (1, 1, 12*4**2)
    assert np.array_equal(reshaped_values[0, 0 ,:], np.arange(12*4**2))