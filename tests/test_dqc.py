import os
from pathlib import Path
from unittest import mock

from gsv.dqc import dqc_wrapper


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

#     assert dqc.n_messages == 48
#     assert dqc.sample_length == 10
#     assert dqc.current_sample_length == 10
#     assert dqc.n_checked_messages == 10
#     assert dqc.any_failed == False

@mock.patch.dict(os.environ, {"FDB_HOME": "/users/lrb_465000454_fdb/databridge", "FDB5_CONFIG_FILE": "/users/lrb_465000454_fdb/databridge/etc/fdb/config.yaml"})
def test_dqc_pass_oversampled(dqc_hl_oversampled):
    dqc = dqc_hl_oversampled
    dqc.run_dqc()

    assert dqc.n_messages == 48
    assert dqc.sample_length == 50
    assert dqc.current_sample_length == None
    assert dqc.n_checked_messages == 48
    assert dqc.any_failed == False