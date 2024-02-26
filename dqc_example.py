import os

from gsv.dqc.dqc_wrapper import DQCWrapper


def main():
    """
    Example script to run the DQC outside of the workflow.
    The script assumes GSV and all its dependencies are
    correctly installed.

    By default the log messages are directed to stderr.
    For directing them to a log file while checking them
    also in the console you can use:

    ```
    python dqc_example.py 2>&1 | tee dqc.log
    ```
    
    By default the production HPC FDB is used to check data.
    The checker can be applied to any FDB by correctly setting the
    FDB_HOME or FDB5_CONFIG_FILE environment variables.

    The run settings can be tuned to the user needs
     - logging_level: set the minimum severity level for messages to
       be logged
     - sample_length: can be set to an integer to only check the first
       N messages of each data profile. Set to `None` to check all
       messages
     - halt_mode: it can be set to 'always', 'end', 'off'. 'always'
       will stop the checker at the first failing message. "end" will
       run untill the end and raise an error in case some message
       failed during check. "off" will run untill the end and won't
       raise any error even at the end. All modes will the error
       messages (as set by logging_level)
     - profile_path: path to the data profiles stored on the GSV
       interface
     - profiles: must be a list or `None`. Used for selecting a set
       of the .yaml files inside `profile_path` to check. For checking
       all profiles, set to None.

    Data profiles used in production are defined inside the GSV
    repository at gsv/dqc/profiles/production. Different profiles
    are used for different models, since still all three models do
    not have identical outputs.
    
    The data selection section will rewrite the default values passed
    thought the profile files. Just check that:
     - For produciton data always set expver: 0001
     - For `date` use either implicit GSV (MARS) form or explicit list
       witrh all the dates.
     - For `model` this shold be either 'IFS-NEMO', 'IFS-FESOM'
       or 'ICON' always in capital letters.
    """
    # Use production HPC FDB
    if "FDB5_CONFIG_FILE" in os.environ:
        del(os.environ["FDB5_CONFIG_FILE"])
    os.environ["FDB_HOME"]="/users/lrb_465000454_fdb"

    # Run settings
    logging_level="DEBUG"
    sample_length = None  # For checking all profiles inside profile_path
    sample_length = 10  # For checking only first N message in each profile
    halt_mode = "off"
    profile_path="/scratch/project_465000454/igonzalez/gsv_interface/gsv/dqc/profiles/production/ifs-nemo"
    profiles = None  # For checking all profiles
    profiles = [  # For checking a subset of profiles
        "sfc_hourly_healpix_standard.yaml",
        "pl_hourly_healpix_standard.yaml",
        "hl_hourly_healpix_standard.yaml",
        "sol_hourly_healpix_standard.yaml",
        "o2d_daily_healpix_standard.yaml",
        "o3d_daily_healpix_standard.yaml"
      ]

    # Selecting data
    expver = "0001"
    date = "20200101/to/20200131"
    model = "IFS-NEMO"
    experiment = "SSP3-7.0"
    activity = "ScenarioMIP"

    # Run DQC Wrapper
    dqc = DQCWrapper(
            profile_path=profile_path,
            profiles=profiles,
            expver=expver,
            date=date,
            model=model,
            experiment=experiment,
            activity=activity,
            logging_level=logging_level,
            sample_length=sample_length,
            halt_mode=halt_mode
            )
    dqc.run_dqc()


if __name__ == '__main__':

    main()
