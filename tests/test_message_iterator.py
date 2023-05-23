from pathlib import Path

import pytest

from gsv.message_iterator import MessageIterator


TESTPATH = Path("/esarchive/scratch/igonzal1/programs/gsv_interface/testfiles")
TESTPATH = Path("tfiles")


def test_message_iterator():
    """
    Test MessageIterator with a GRIB file
    containing 10 messages. Test that all
    messages are correctly retrieved by
    checking the header and tail of each
    message. Test that after the last messages
    a StopIteration is raised.
    """
    filename = TESTPATH / "sst_small.grb"

    with open(filename, 'rb') as f:
        iterator = MessageIterator(f)
        N_MESSAGES = 10

        # Check messages are correctly retrieved
        for i in range(N_MESSAGES):
            msg = next(iterator)
            assert msg[:4] == b'GRIB'  # Check GRIB header
            assert msg[-4:] == b'7777'  # Check GRIB tail

        # Test iteration ends after last message
        with pytest.raises(StopIteration):
            next(iterator)


def test_grib2():
    """
    Docstrings
    """
    filename = TESTPATH / "sst_small_grb2.grb"

    with open(filename, 'rb') as f:
        iterator = MessageIterator(f)

        # Check messages are correctly retrieved
        for msg in iterator:
            assert msg[:4] == b'GRIB'  # Check GRIB header
            assert msg[-4:] == b'7777'  # Check GRIB tail

        # Test iteration ends after last message
        with pytest.raises(StopIteration):
            next(iterator)


def test_skip_trailling():
    """
    Docstrings
    """
    filename = TESTPATH / "sst_small_trailling.grb"

    with open(filename, 'rb') as f:
        iterator = MessageIterator(f)

        # Check messages are correctly retrieved
        msg = next(iterator)
        assert msg[:4] == b'GRIB'  # Check GRIB header
        assert msg[-4:] == b'7777'  # Check GRIB tail

        # Test four bytes are correctly skipped
        offset = iterator.next_message_offset
        iterator._check_message_available()
        assert iterator.next_message_offset == offset + 4
        msg = next(iterator)

        # Test gaps bigger than 100 raise an exception
        # Test iteration ends after last message
        with pytest.raises(Exception):
            iterator._check_message_available()
