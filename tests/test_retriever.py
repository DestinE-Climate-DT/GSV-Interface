import numpy as np
import pytest

from gsv.retriever import GSVRetriever
from gsv.grids import LonLatGrid


def test_get_input_grid(gsv_input_grid):
    assert gsv_input_grid.input_grid == LonLatGrid(5000, 2500)


def test_get_output_grid(gsv_input_grid, basic_request):
    gsv_input_grid._get_output_grid(basic_request)
    assert gsv_input_grid.output_grid == LonLatGrid(5000, 2500)


def test_get_output_grid_interp(gsv_input_grid, request_interp_nn):
    gsv_input_grid._get_output_grid(request_interp_nn)
    assert gsv_input_grid.output_grid == LonLatGrid(5, 5)


def test_get_interpolation_method(gsv_input_grid, basic_request):
    gsv_input_grid._get_interpolation_method(basic_request)
    assert gsv_input_grid.interpolation_method == None


def test_get_interpolation_method_interp(gsv_input_grid, request_interp_nn):
    gsv_input_grid._get_interpolation_method(request_interp_nn)
    assert gsv_input_grid.interpolation_method == 'nn'


def test_get_interpolation_method_default(gsv_input_grid, request_interp_nn):
    del(request_interp_nn["method"])
    gsv_input_grid._get_interpolation_method(request_interp_nn)
    assert gsv_input_grid.interpolation_method == 'nn'


def test_method_without_grid(gsv_input_grid, request_interp_nn):
    del(request_interp_nn["grid"])

    with pytest.warns(UserWarning, match="Interpolation will be skipped"):
        gsv_input_grid._get_interpolation_method(request_interp_nn)

    assert gsv_input_grid.interpolation_method == None


def test_fdb_retrieve(basic_request):
    gsv = GSVRetriever()
    reader = gsv._retrieve(basic_request)
    assert reader.read(4) == b'GRIB'


def test_fdb_retrieve_no_data():
    gsv = GSVRetriever()
    reader = gsv._retrieve({"param": "165"})
    assert reader.read(1) == b''


def test_decode_messages():
    gsv = GSVRetriever()
    filename = "tfiles/sst_small.grb"
    with open(filename, 'rb') as f:
        gsv.input_grid = LonLatGrid(180, 91)

        # Equivalent to .request_data(), bypassing pyfdb.retrieve()
        gsv.datareader = f
        gsv.output_grid = gsv.input_grid
        gsv._decode_messages()
        gsv._create_dataset()

        assert gsv.output_grid.grid_id == "r180x91"
        assert 'sst' in gsv.data_variables
        assert set(gsv.ds.data_vars) == {"sst"}


def test_data_request(basic_request):
    gsv = GSVRetriever()
    gsv.request_data(basic_request)

    assert gsv.output_grid.grid_id == "r5000x2500"
    assert gsv.interpolation_method == None
    assert '10u' in gsv.data_variables
    assert '10v' in gsv.data_variables
    assert '2t' in gsv.data_variables
    assert set(gsv.ds.data_vars) == {"10u", "2t", "10v"}
    assert not np.isnan(gsv.ds["10u"].values).any()
    assert not np.isnan(gsv.ds["10v"].values).any()
    assert not np.isnan(gsv.ds["2t"].values).any()

def test_data_request_interpolation(basic_request):
    gsv = GSVRetriever()
    basic_request["grid"] = (5, 5)
    gsv.request_data(basic_request)

    assert gsv.output_grid.grid_id == "r5x5"
    assert gsv.interpolation_method == 'nn'
    assert '10u' in gsv.data_variables
    assert '2t' in gsv.data_variables
    assert set(gsv.ds.data_vars) == {"10u", "10v", "2t"}
    assert "weights_nn_r5000x2500_r5x5_atmos" in gsv.weights
    assert not np.isnan(gsv.ds["10u"].values).any()
    assert not np.isnan(gsv.ds["2t"].values).any()


def test_clear_data(gsv_with_data):
    gsv_with_data.clear_data()

    assert gsv_with_data.output_grid == None
    assert gsv_with_data.interpolation_method == None
    assert gsv_with_data.data_variables == {}
    assert 'dummy' in gsv_with_data.weights


def test_clear_data_weights(gsv_with_data):
    gsv_with_data.clear_data(clear_weights=True)

    assert gsv_with_data.output_grid == None
    assert gsv_with_data.interpolation_method == None
    assert gsv_with_data.data_variables == {}
    assert gsv_with_data.weights == {}


def test_data_request_non_empty(gsv_with_data, basic_request):
    gsv = gsv_with_data
    gsv.request_data(basic_request)

    assert gsv.output_grid.grid_id == "r5000x2500"
    assert gsv.interpolation_method == None
    assert '10u' in gsv.data_variables
    assert '2t' in gsv.data_variables
    assert set(gsv.ds.data_vars) == {"10u", "10v", "2t"}
    assert 'dummy' in gsv.weights
    assert not np.isnan(gsv.ds["10u"].values).any()
    assert not np.isnan(gsv.ds["10v"].values).any()
    assert not np.isnan(gsv.ds["2t"].values).any()


def test_no_datareader_fails():
    gsv = GSVRetriever()

    with pytest.raises(Exception):
        gsv._decode_messages()


# def test_invalid_method_fail(basic_request):
#     gsv = GSVRetriever()
#     interpolate = (180, 91)
#     basic_request["method"] = 'dummy'

#     with pytest.raises(InvalidInterpolationMethodError):
#         gsv.request_data(request, interpolate, method)
