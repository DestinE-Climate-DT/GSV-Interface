#!/bin/bash

# Activate conda environment
conda activate /gpfs/scratch/bsc32/bsc032591/envs/gsv-dev

# Config FDB5
export FDB_HOME=/gpfs/projects/ehpc01/gsv_files/fdb-long

# GSV Config
export GSV_WEIGHTS_PATH=/gpfs/projects/ehpc01/gsv_files/gsv_weights
export GSV_TEST_FILES=/gpfs/projects/ehpc01/gsv_files/gsv_test_files
export GRID_DEFINITION_PATH=/gpfs/projects/ehpc01/gsv_files/grid_definitions
