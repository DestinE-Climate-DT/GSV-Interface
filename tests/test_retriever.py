import numpy as np
import xarray as xr
import pytest

from gsv.retriever import GSVRetriever
from gsv.grids import LonLatGrid
from gsv.exceptions import MissingGSVMessageError, MissingDatasetError


def test_get_input_grid(gsv_input_grid):
    assert gsv_input_grid.input_grid == LonLatGrid(5000, 2500)


def test_get_output_grid(gsv_input_grid, basic_request):
    gsv_input_grid._get_output_grid(basic_request)
    assert gsv_input_grid.output_grid == LonLatGrid(5000, 2500)


def test_get_output_grid_interp(gsv_input_grid, request_interp_nn):
    gsv_input_grid._get_output_grid(request_interp_nn)
    assert gsv_input_grid.output_grid == LonLatGrid(5, 5)


def test_get_interpolation_method_none(gsv_input_grid, basic_request):
    gsv_input_grid._get_interpolation_method(basic_request)
    assert gsv_input_grid.interpolation_method == None


def test_get_interpolation_method_interp(
    gsv_input_grid, request_interp_nn, request_interp_con
    ):
    gsv_input_grid._get_interpolation_method(request_interp_nn)
    assert gsv_input_grid.interpolation_method == 'nn'

    gsv_input_grid._get_interpolation_method(request_interp_con)
    assert gsv_input_grid.interpolation_method == 'con'


def test_get_output_region(basic_request):
    gsv = GSVRetriever()
    basic_request["area"] = (70.0, -10.0, 30.0, 40.0)
    with pytest.raises(NotImplementedError):
        gsv._get_output_region(basic_request)


def test_fdb_retrieve(basic_request):
    gsv = GSVRetriever()
    reader = gsv._retrieve(basic_request)
    assert reader.read(4) == b'GRIB'


def test_fdb_retrieve_missing_data():
    gsv = GSVRetriever()
    reader = gsv._retrieve({"param": "165"})
    assert reader.read(1) == b''

def test_fdb_list(basic_request):
    gsv = GSVRetriever()
    field_list = list(gsv._list(basic_request))
    assert len(field_list) == 12

def test_fdb_list_missing_data(basic_request):
    gsv = GSVRetriever()
    basic_request["date"] = "19970323"
    field_list = list(gsv._list(basic_request))
    assert not field_list

def test_add_array_sfc(da_sfc_atmos):
    gsv = GSVRetriever()
    gsv._add_array(da_sfc_atmos)
    assert '2t' in gsv.data_variables
    assert 'sfc' in gsv.data_variables["2t"]
    assert isinstance(gsv.data_variables["2t"]["sfc"], xr.DataArray)


def test_add_array_pl(da_pl_atmos):
    gsv = GSVRetriever()
    gsv._add_array(da_pl_atmos)
    assert '2t' in gsv.data_variables
    assert 0 in gsv.data_variables["2t"]
    assert isinstance(gsv.data_variables["2t"][0], xr.DataArray)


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
        assert np.isnan(gsv.ds["sst"].values).any()


def test_decode_before_retrieve():
    gsv = GSVRetriever()

    with pytest.raises(MissingDatasetError):
        gsv._decode_messages()


def test_create_dataset_sfc(da_sfc_atmos):
    gsv = GSVRetriever()
    gsv._add_array(da_sfc_atmos)
    gsv._create_dataset()

    assert isinstance(gsv.ds, xr.Dataset)
    assert isinstance(gsv.ds["2t"], xr.DataArray)
    assert gsv.ds["2t"].dims == ("time", "lat", "lon")

def test_create_dataset_pl(da_pl_atmos):
    gsv = GSVRetriever()
    gsv._add_array(da_pl_atmos)
    gsv._create_dataset()

    assert isinstance(gsv.ds, xr.Dataset)
    assert isinstance(gsv.ds["2t"], xr.DataArray)
    assert gsv.ds["2t"].dims == ("time", "height", "lat", "lon")


def test_check_messages_in_fdb(basic_request):
    gsv = GSVRetriever()
    gsv.check_messages_in_fdb(basic_request)
    gsv.check_messages_in_fdb(basic_request, process_request=True)


def test_check_messages_in_fdb_missing(basic_request):
    gsv = GSVRetriever()
    basic_request["date"] = "19970323"

    with pytest.raises(MissingGSVMessageError):
        gsv.check_messages_in_fdb(basic_request)

def test_request_data_sfc(basic_request):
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


def test_request_data_pl(basic_request):
    basic_request["param"] = "129"
    basic_request["levtype"] = "pl"
    basic_request["levelist"] = ["1000", "500"]
    gsv = GSVRetriever()
    gsv.request_data(basic_request)

    assert gsv.output_grid.grid_id == "r5000x2500"
    assert gsv.interpolation_method == None
    assert 'z' in gsv.data_variables
    assert set(gsv.ds.data_vars) == {"z"}
    assert not np.isnan(gsv.ds["z"].values).any()


def test_data_request_interpolation(basic_request):
    gsv = GSVRetriever()
    basic_request["grid"] = (72.0, 36.0)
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


def test_all_data_available():
    gsv = GSVRetriever()
    request = {}
    request["levtype"] = "sfc"
    request["step"] = "0"
    request["date"] = [f"{20050401 + i:8d}" for i in range(5)]
    request["time"] = [f"{100 * i:04d}" for i in range(24)]
    request["param"] = [
    "sf", "sshf", "slhf", "msl", "tcc", "10u", "10v", "2t",
    "2d", "ssrd", "strd", "ssr", "str", "tsr", "ttr", "10si", "tp",
    "skt", "nsf", "100u", "100v", "100si", "10wdir"
    ]

    gsv.check_messages_in_fdb(request, process_request=True)

    request["levtype"] = "pl"
    request["levelist"] = ["1000", "500", "300"]
    request["param"] = ["z", "r"]
    gsv.check_messages_in_fdb(request, process_request=True)