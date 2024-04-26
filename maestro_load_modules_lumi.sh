#!/bin/bash

# Use ClimateDT paths
# module use /project/project_465000454/devaraju/modules/LUMI/22.08/C
module use /project/project_465000454/devaraju/modules/LUMI/23.03/C

# Load modules
module purge
module load ecCodes/2.33.0-cpeCray-23.03
module load fdb/5.11.94-cpeCray-23.03
module load eckit/1.25.0-cpeCray-23.03
module load metkit/1.11.0-cpeCray-23.03

# Config FDB5
#export FDB5_CONFIG_FILE=/scratch/project_465000454/igonzalez/fdb-long/config.yaml
export FDB5_CONFIG_FILE=/projappl/project_465000454/experiments/hz9n/config.yaml

# GSV Config
export GSV_WEIGHTS_PATH=/scratch/project_465000454/igonzalez/gsv_weights
export GSV_TEST_FILES=/scratch/project_465000454/igonzalez/gsv_test_files
export GRID_DEFINITION_PATH=/scratch/project_465000454/igonzalez/grid_definitions

# Paths for running scripts with both gsv-interface and maestro-core packages
export PATH=/projappl/project_465000454/devaraju/softwares/LUMI23.03/python3.12-climatedt/bin/:$PATH
export PYTHONPATH=$PYTHONPATH:/scratch/project_465000454/chaine/maestro-core/install/lib/python3.11/site-packages/maestro_core
export PYTHONPATH=$PYTHONPATH:/scratch/project_465000454/chaine/gsv_interface
export MSTRO_LIBRARIAN_PATH=/scratch/project_465000454/chaine/maestro-core/examples/
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/projappl/project_465000454/devaraju/softwares/LUMI23.03/fdb-5.11.94/lib64
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/projappl/project_465000454/devaraju/softwares/LUMI23.03/eccodes-2.33.0/lib64

# Maestro env
export MSTRO_OFI_PROVIDER="tcp"

