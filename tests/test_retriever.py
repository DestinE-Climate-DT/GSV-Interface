import numpy as np
import xarray as xr
import pytest
from unittest import mock
import os

from gsv.retriever import GSVRetriever
from gsv.grids import LonLatGrid
from gsv.area import RectangularAreaSelector
from gsv.exceptions import (
    MissingGSVMessageError, MissingDatasetError, MissingDatareaderError,
    MissingKeyError, InvalidLoggingLevelError
)


def test_get_input_grid(gsv_with_datareader):
    assert gsv_with_datareader.input_grid == LonLatGrid(180, 91)


def test_get_input_grid_no_datareader():
    gsv = GSVRetriever()

    with pytest.raises(MissingDatareaderError):
        gsv._get_input_grid()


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
    basic_request["grid"] = "1.0/1.0"
    basic_request["area"] = [70.0, -10.0, 30.0, 40.0]
    gsv._get_output_area(basic_request)

    assert gsv.area == RectangularAreaSelector([70.0, -10.0, 30.0, 40.0])


def test_fdb_retrieve(fdb_request):
    gsv = GSVRetriever()
    reader = gsv._retrieve(fdb_request)
    assert reader.read(4) == b'GRIB'


def test_fdb_retrieve_missing_data():
    gsv = GSVRetriever()
    reader = gsv._retrieve({"param": "165"})
    assert reader.read(1) == b''


def test_fdb_list(fdb_request):
    gsv = GSVRetriever()
    field_list = list(gsv._list(fdb_request))
    assert len(field_list) == 12


def test_fdb_list_missing_data(fdb_request):
    gsv = GSVRetriever()
    fdb_request["date"] = "19970323"
    field_list = list(gsv._list(fdb_request))
    assert not field_list


def test_add_array_sfc(da_sfc_atmos):
    gsv = GSVRetriever()
    gsv._add_array(da_sfc_atmos)
    assert '2t' in gsv.data_variables
    assert 'sfc' in gsv.data_variables["2t"]
    assert isinstance(gsv.data_variables["2t"]["sfc"], list)
    assert len(gsv.data_variables["2t"]["sfc"]) == 1
    assert isinstance(gsv.data_variables['2t']["sfc"][0], xr.DataArray)


def test_add_array_pl(da_pl_atmos):
    gsv = GSVRetriever()
    gsv._add_array(da_pl_atmos)
    assert '2t' in gsv.data_variables
    assert 0 in gsv.data_variables["2t"]
    assert isinstance(gsv.data_variables["2t"][0], list)
    assert len(gsv.data_variables["2t"][0]) == 1
    assert isinstance(gsv.data_variables["2t"][0][0], xr.DataArray)


def test_decode_messages(gsv_with_datareader):
    gsv = gsv_with_datareader
    gsv.logger = gsv._get_logger('INFO')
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
    gsv.input_grid = LonLatGrid(10, 10)
    gsv._add_array(da_sfc_atmos)
    gsv._create_dataset()

    assert isinstance(gsv.ds, xr.Dataset)
    assert isinstance(gsv.ds["2t"], xr.DataArray)
    assert gsv.ds["2t"].dims == ("time", "lat", "lon")

def test_create_dataset_pl(da_pl_atmos):
    gsv = GSVRetriever()
    gsv.input_grid = LonLatGrid(10, 10)
    gsv._add_array(da_pl_atmos)
    gsv._create_dataset()

    assert isinstance(gsv.ds, xr.Dataset)
    assert isinstance(gsv.ds["2t"], xr.DataArray)
    assert gsv.ds["2t"].dims == ("time", "level", "lat", "lon")


def test_check_messages_in_fdb(fdb_request):
    gsv = GSVRetriever()
    gsv.check_messages_in_fdb(fdb_request, process_request=False)
    gsv.check_messages_in_fdb(fdb_request, process_request=True)


def test_check_messages_in_fdb_missing(fdb_request):
    gsv = GSVRetriever()
    fdb_request["date"] = "19970323"

    with pytest.raises(MissingGSVMessageError):
        gsv.check_messages_in_fdb(fdb_request)


def test_check_messages_in_fdb_missing_keys(fdb_request):
    gsv = GSVRetriever()
    del(fdb_request["domain"])
    with pytest.raises(MissingKeyError):
        gsv.check_messages_in_fdb(fdb_request, process_request=False)


def test_request_data_fdb_sfc(fdb_request):
    gsv = GSVRetriever()
    gsv.request_data(fdb_request, check_messages_in_fdb=True)

    assert gsv.input_grid.grid_id == "O400"
    assert gsv.output_grid.grid_id == "O400"
    assert gsv.interpolation_method == None
    assert '10u' in gsv.data_variables
    assert '10v' in gsv.data_variables
    assert '2t' in gsv.data_variables
    assert set(gsv.ds.data_vars) == {"10u", "2t", "10v"}
    assert not np.isnan(gsv.ds["10u"].values).any()
    assert not np.isnan(gsv.ds["10v"].values).any()
    assert not np.isnan(gsv.ds["2t"].values).any()


def test_request_data_fdb_pl(fdb_request):
    fdb_request["param"] = "129"
    fdb_request["levtype"] = "pl"
    fdb_request["levelist"] = ["850", "500"]
    gsv = GSVRetriever()
    gsv.request_data(fdb_request)

    assert gsv.output_grid.grid_id == "O400"
    assert gsv.interpolation_method == None
    assert 'z' in gsv.data_variables
    assert set(gsv.ds.data_vars) == {"z"}
    assert not np.isnan(gsv.ds["z"].values).any()


def test_data_request_fdb_interpolation(fdb_request):
    gsv = GSVRetriever()
    fdb_request["grid"] = (72.0, 36.0)
    gsv.request_data(fdb_request)

    assert gsv.input_grid.grid_id == "O400"
    assert gsv.output_grid.grid_id == "r5x5"
    assert gsv.interpolation_method == 'nn'
    assert '10u' in gsv.data_variables
    assert '10v' in gsv.data_variables
    assert '2t' in gsv.data_variables
    assert set(gsv.ds.data_vars) == {"10u", "10v", "2t"}
    assert "weights_nn_O400_r5x5_atmos" in gsv.weights
    assert not np.isnan(gsv.ds["10u"].values).any()
    assert not np.isnan(gsv.ds["10v"].values).any()
    assert not np.isnan(gsv.ds["2t"].values).any()

def test_data_request_fdb_area(fdb_request_area):
    gsv = GSVRetriever()
    gsv.request_data(fdb_request_area)

    assert abs(min(gsv.ds.coords["lat"].values) +89.5) < 1e-5
    assert abs(max(gsv.ds.coords["lat"].values) - 89.5) < 1e-5
    assert abs(min(gsv.ds.coords["lon"].values) - 0.0) < 1e-5
    assert abs(max(gsv.ds.coords["lon"].values) - 180.0) < 1e-5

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


def test_data_request_non_empty(gsv_with_data, fdb_request):
    gsv = gsv_with_data
    gsv.request_data(fdb_request)

    assert gsv.output_grid.grid_id == "O400"
    assert gsv.interpolation_method == None
    assert '10u' in gsv.data_variables
    assert '10v' in gsv.data_variables
    assert '2t' in gsv.data_variables
    assert 'dummy' not in gsv.data_variables
    assert set(gsv.ds.data_vars) == {"10u", "10v", "2t"}
    assert 'dummy' in gsv.weights
    assert not np.isnan(gsv.ds["10u"].values).any()
    assert not np.isnan(gsv.ds["10v"].values).any()
    assert not np.isnan(gsv.ds["2t"].values).any()


def test_invalid_logging_level():
    with pytest.raises(InvalidLoggingLevelError):
        gsv = GSVRetriever(logging_level="DUMMY")


def test_missing_data_error(basic_request):
    gsv = GSVRetriever()
    basic_request["date"]="19000101"
    gsv.datareader = gsv._retrieve(basic_request)

    with pytest.raises(MissingGSVMessageError):
        gsv._get_input_grid()

# Test disabled because 1- it's more a test for FDB than a test for gsv
# and 2- it slows down the test suite too much
#def test_all_data_available(complete_request_sfc, complete_request_pl):
#   pass
#     gsv = GSVRetriever()

#     gsv.check_messages_in_fdb(
#         complete_request_sfc, process_request=True
#         )
#     gsv.check_messages_in_fdb(
#         complete_request_pl, process_request=True
#     )

@mock.patch.dict(os.environ, {"FDB_HOME": "/users/lrb_465000454_fdb/databridge", "FDB5_CONFIG_FILE": "/users/lrb_465000454_fdb/databridge/etc/fdb/config.yaml"})
def test_databridge_retrieval(fdb_new_hourly_request):
    gsv = GSVRetriever()
    gsv.request_data(fdb_new_hourly_request, use_stream_iterator=True)
    assert gsv.ds.sizes["time"] == 4