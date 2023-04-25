#!/bin/bash

# Use ClimateDT paths
module use /project/project_462000048/devaraju/EasyBuild/modules/LUMI/22.08/C

# Load modules
module purge
module load fdb/5.11.3-cpeCray-22.08 multio/1.7.0-cpeCray-22.08 cdsapi/0.5.1-cpeCray-22.08 python-xarray/3.10.6-cpeCray-22.08 pyfdb/0.0.2-cpeCray-22.08 eccodes-python/2.26.0-cpeCray-22.08
module load healpy

# Config FDB5
export FDB5_CONFIG_FILE=/scratch/project_462000048/igonzalez/fdb-test/config.yaml
export GSV_WEIGHTS_PATH=/scratch/project_462000048/igonzalez/gsv_weights

# Load interface src
SRC_DIR=$PWD/
export PYTHONPATH=$SRC_DIR:$PYTHONPATH
