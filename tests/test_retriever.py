from gsv.retriever import GSVRetriever
from gsv.grids import LonLatGrid


request = {
    "time": ["0000", "0600", "1200", "1800"],
    "date": ["19791001", "19791002"],
    "levelist": ["0"]
}

gsv = GSVRetriever()


# def test_count_timesteps():
#     assert gsv.ntimesteps == 4 * 2


# def test_count_levels():
#     assert gsv.nlevels == 1


# def test_input_grid():
#     assert gsv.input_grid == LonLatGrid(2560, 1280)


def test_message_decoding():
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
