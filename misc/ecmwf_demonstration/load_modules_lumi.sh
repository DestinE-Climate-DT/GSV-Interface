#!/bin/bash

# Use ClimateDT paths
# module use /project/project_465000454/devaraju/modules/LUMI/22.08/C
module use /project/project_465000454/devaraju/modules/LUMI/23.03/C

# Load modules
module purge
module load ecCodes/2.32.5-cpeCray-23.03
module load fdb/5.11.111-cpeCray-23.03
module load eckit/1.25.0-cpeCray-23.03
module load metkit/1.11.0-cpeCray-23.03
module load python-climatedt/3.11.7-cpeCray-23.03

# Set Production HPC FDB
export FDB_HOME=/users/lrb_465000454_fdb

# GSV Config
export GSV_WEIGHTS_PATH=/scratch/project_465000454/igonzalez/gsv_weights
export GSV_TEST_FILES=/scratch/project_465000454/igonzalez/gsv_test_files
export GRID_DEFINITION_PATH=/scratch/project_465000454/igonzalez/grid_definitions

export PYTHONPATH=/scratch/project_465000454/igonzalez/gsv_interface:$PYTHONPATH
