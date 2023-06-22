#!/bin/bash

# Use ClimateDT paths
module use /project/project_465000454/devaraju/modules/LUMI/22.08/C

# Load modules
module purge
module load pyfdb/0.0.2-cpeCray-22.08
module load ecCodes/2.30.0-cpeCray-22.08
module load python-climatedt/3.11.3-cpeCray-22.08.lua

# Config FDB5
export FDB5_CONFIG_FILE=/scratch/project_465000454/igonzalez/fdb-test/config.yaml

# GSV Config
export GSV_WEIGHTS_PATH=/scratch/project_465000454/igonzalez/gsv_weights
export GSV_TEST_FILES=/scratch/project_465000454/igonzalez/gsv_test_files
export GRID_DEFINITION_PATH=/scratch/project_465000454/igonzalez/grid_definitions

# Load interface src
SRC_DIR=$PWD/
export PYTHONPATH=$SRC_DIR:$PYTHONPATH
