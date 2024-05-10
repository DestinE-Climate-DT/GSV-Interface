import os
from pathlib import Path
from unittest import mock

import eccodes as ecc
import pytest

from gsv.dqc import dqc_wrapper
from gsv.dqc.spatial_completeness_checker import SpatialCompletenessChecker
from gsv.dqc.spatial_consistency_checker import SpatialConsistencyChecker
from gsv.dqc.standard_compliance_checker import StandardComplianceChecker
from gsv.dqc.physical_plausibility_checker import PhysicalPlausibilityChecker
from gsv.iterator import MessageIterator

from gsv.exceptions import (
    DQCInvalidHaltModeError
)


@mock.patch.dict(os.environ, {"FDB_HOME": "/users/lrb_465000454_fdb/databridge", "FDB5_CONFIG_FILE": "/users/lrb_465000454_fdb/databridge/etc/fdb/config.yaml"})
def test_dqc_pass_full(dqc_hl_full):
    dqc = dqc_hl_full
    dqc.run_dqc()

    assert dqc.n_messages == 48
    assert dqc.sample_length == None
    assert dqc.current_sample_length == None
    assert dqc.n_checked_messages == 48
    assert dqc.any_failed == False

@mock.patch.dict(os.environ, {"FDB_HOME": "/users/lrb_465000454_fdb/databridge", "FDB5_CONFIG_FILE": "/users/lrb_465000454_fdb/databridge/etc/fdb/config.yaml"})
def test_dqc_pass_subsampled(dqc_hl_subsampled):
    dqc = dqc_hl_subsampled
    dqc.run_dqc()

    assert dqc.n_messages == 48
    assert dqc.sample_length == 10
    assert dqc.current_sample_length == 10
    assert dqc.n_checked_messages == 10
    assert dqc.any_failed == False

@mock.patch.dict(os.environ, {"FDB_HOME": "/users/lrb_465000454_fdb/databridge", "FDB5_CONFIG_FILE": "/users/lrb_465000454_fdb/databridge/etc/fdb/config.yaml"})
def test_dqc_pass_oversampled(dqc_hl_oversampled):
    dqc = dqc_hl_oversampled
    dqc.run_dqc()

    assert dqc.n_messages == 48
    assert dqc.sample_length == 50
    assert dqc.current_sample_length == None
    assert dqc.n_checked_messages == 48
    assert dqc.any_failed == False

def test_dqc_fail_standard_compliance(dqc_dac_passed, grib_tempfile_wrong_tables_version):
    iterator = MessageIterator(grib_tempfile_wrong_tables_version)
    dqc = dqc_dac_passed
    dqc.run_message_checker(
        request=dqc.request,
        iterator=iterator
    )
    assert dqc.profile_status == 2


def test_dqc_fail_spatial_consistency(dqc_dac_passed, grib_tempfile_h128_ring):
    iterator = MessageIterator(grib_tempfile_h128_ring)
    dqc = dqc_dac_passed
    dqc.run_message_checker(
        request=dqc.request,
        iterator=iterator
    )
    assert dqc.profile_status == 4

def test_dqc_fail_spatial_completeness(dqc_dac_passed, grib_tempfile_wrong_bitmap):
    iterator = MessageIterator(grib_tempfile_wrong_bitmap)
    dqc = dqc_dac_passed
    dqc.run_message_checker(
        request=dqc.request,
        iterator=iterator
    )
    assert dqc.profile_status == 8

def test_dqc_fail_physical_plausibility(dqc_dac_passed, grib_tempfile_wrong_values):
    iterator = MessageIterator(grib_tempfile_wrong_values)
    dqc = dqc_dac_passed
    dqc.run_message_checker(
        request=dqc.request,
        iterator=iterator
    )
    assert dqc.profile_status == 16

def test_dqc_pp_max_temperature(eccodes_msgid_h128_nest, debug_logger):
    msgid = eccodes_msgid_h128_nest
    variable_db = dqc_wrapper.DQCWrapper.read_variable_database()
    values = ecc.codes_get_array(msgid, 'values')
    values[10] = 400.0
    ecc.codes_set_array(msgid, 'values', values)
    checker = PhysicalPlausibilityChecker(msgid, logger=debug_logger, variable_db=variable_db)
    checker.run()

    assert checker.status == 1

def test_dqc_pp_min_temperature(eccodes_msgid_h128_nest, debug_logger):
    msgid = eccodes_msgid_h128_nest
    variable_db = dqc_wrapper.DQCWrapper.read_variable_database()
    values = ecc.codes_get_array(msgid, 'values')
    values[10] = 100.0
    ecc.codes_set_array(msgid, 'values', values)
    checker = PhysicalPlausibilityChecker(msgid, logger=debug_logger, variable_db=variable_db)
    checker.run()

    assert checker.status == 1

def test_dqc_pp_unknown_variable(eccodes_msgid_h128_nest, debug_logger):
    msgid = eccodes_msgid_h128_nest
    variable_db = dqc_wrapper.DQCWrapper.read_variable_database()
    ecc.codes_set(msgid, 'parameterCategory', 1)
    ecc.codes_set(msgid, 'parameterNumber', 93)  # 228037 (2rhw)
    checker = PhysicalPlausibilityChecker(msgid, logger=debug_logger, variable_db=variable_db)
    checker.run()

    assert checker.status == 1

def test_dqc_spatcon_wrong_ordering(eccodes_msgid_h128_nest, debug_logger):
    msgid = eccodes_msgid_h128_nest
    ecc.codes_set(msgid, 'ordering', 0)
    grid_config = Path(dqc_wrapper.__file__).parent / "profiles/grids/healpix_128_nest.yaml"
    keys = dqc_wrapper.DQCWrapper.load_yaml_file(grid_config)
    checker = SpatialConsistencyChecker(msgid=msgid, keys=keys, logger=debug_logger)
    checker.run()

    assert checker.status == 1

def test_dqc_spatcon_wrong_nside(eccodes_msgid_h128_nest, debug_logger):
    msgid = eccodes_msgid_h128_nest
    ecc.codes_set(msgid, 'Nside', 32)
    grid_config = Path(dqc_wrapper.__file__).parent / "profiles/grids/healpix_128_nest.yaml"
    keys = dqc_wrapper.DQCWrapper.load_yaml_file(grid_config)
    checker = SpatialConsistencyChecker(msgid=msgid, keys=keys, logger=debug_logger)
    checker.run()

    assert checker.status == 1

def test_dqc_spatcom_wrong_bitmap_atmos(eccodes_msgid_h128_nest, debug_logger):
    msgid = eccodes_msgid_h128_nest
    ecc.codes_set(msgid, 'bitMapIndicator', 0)
    checker = SpatialCompletenessChecker(msgid=msgid, logger=debug_logger)
    checker.run()

    assert checker.status == 1

def test_dqc_spatcom_wrong_bitmap_ocean(eccodes_msgid_h128_nest, debug_logger):
    msgid = eccodes_msgid_h128_nest
    # Set paramId to 262101 (tos)
    ecc.codes_set(msgid, 'discipline', 10)
    ecc.codes_set(msgid, 'parameterCategory', 3)
    ecc.codes_set(msgid, 'parameterNumber', 3)
    ecc.codes_set(msgid, 'typeOfFirstFixedSurface', 160)
    ecc.codes_set(msgid, 'typeOfSecondFixedSurface', 255)
    ecc.codes_set(msgid, 'scaledValueOfFirstFixedSurface', 0)
    ecc.codes_set(msgid, 'scaleFactorOfFirstFixedSurface', 0)
    checker = SpatialCompletenessChecker(msgid=msgid, logger=debug_logger)
    checker.run()

    assert checker.status == 1

def test_dqc_stdcom_wrong_table_version(eccodes_msgid_h128_nest, debug_logger):
    msgid = eccodes_msgid_h128_nest
    ecc.codes_set(msgid, 'tablesVersion', 32)
    checker = StandardComplianceChecker(msgid=msgid, logger=debug_logger)
    checker.run()

    assert checker.status == 1

def test_dqc_stdcom_wrong_centre(eccodes_msgid_h128_nest, debug_logger):
    msgid = eccodes_msgid_h128_nest
    ecc.codes_set(msgid, 'centre', 0)
    checker = StandardComplianceChecker(msgid=msgid, logger=debug_logger)
    checker.run()

    assert checker.status == 1

def test_dqc_stdcom_wrong_prodtype(eccodes_msgid_h128_nest, debug_logger):
    msgid = eccodes_msgid_h128_nest
    ecc.codes_set(msgid, 'productionStatusOfProcessedData', 13)
    checker = StandardComplianceChecker(msgid=msgid, logger=debug_logger)
    checker.run()

    assert checker.status == 1

def test_invalid_halt_mode():
    with pytest.raises(DQCInvalidHaltModeError):
        dqc = dqc_wrapper.DQCWrapper(
            profile_path = "dummy",
            halt_mode = "dummy"
        )

def test_invalid_profile_file():
    dqc = dqc_wrapper.DQCWrapper(
        profile_path=".",
        profiles=["dummy.yaml"]
        )

    assert not dqc.profiles
