.. role:: red-bold
.. role:: green-bold

Data Quality Checker
====================

DQC Overwiew
------------

The DQC (Data Quality Checker) is a tool developed to check the quality of the ClimateDT data.

The DQC is composed of several checkers that are run in sequence. Each checker is responsible for checking a specific aspect of the data.

The first of the checkers is the ``Data Availability Checker``. This is run once per profile (for more information about what are DQC profiles, refer to :ref:`dqc-profiles-section`) and ensures that all the expected data is available in the FDB. This checker cannot be disabled through the DQC API.

After the ``Data Availability Checker``, the GRIB messages are read one by one and the rest of the checkers are applied to each GRIB message. This checkers can be individually enabled or disabled through the DQC API. The checkers are:

 - ``Standard Compliance Checker``: checks the compliance of the GRIB metadata with standards.
 - ``Spatial Completeness Checker``: checks the presence or absence of masked values at the ocean.
 - ``Spatial Consistency Checker``: checks the spatial metadata such as the grid type, the grid resolution, etc.
 - ``Physical Plausibility Checker``: checks the physical plausibility of the data.


Running the DQC
---------------

DQCWrapper
__________

The DQC is run using the ``DQCWrapper`` class. This class is the main entrypoint for the DQC and manages all the different configuration possibilities.

The basic syntax for running the DQC is:

.. code-block:: python

    from gsv.dqc import DQCWrapper

    dqc = DQCWrapper(profile_path="path/to/profiles")
    dqc.run()

The ``profile_path`` argument is the only required argument. This tells the DQC where to find the profile files that define the expected data. For more information about the DQC profiles check :ref:`dqc-profiles-section`.

Enabling and disabling individual checkers:
___________________________________________

The individual checkers can be enabled or disabled  through the API with the following arguments:

.. code-block:: python

    dqc = DQCWrapper(
        profile_path="path/to/profiles",
        check_standard_compliance=False,
        check_spatial_completeness=True,
        check_spatial_consistency=True,
        check_physical_plausibility=False
    )

By default all the checks are enabled.

Halting modes: *always*, *end* and *off*
____________________________________________

The DQC can be run in three different halt modes: ``always``, ``end`` and ``off``. This is controlled by the ``halt_mode`` argument:

.. code-block:: python

    dqc = DQCWrapper(
        profile_path="path/to/profiles",
        halt_mode="always"
    )

This argument controls the behaviour of the DQC when an error is found.

 - **always**: the DQC will stop at the first error found, and will raise a specific exception for that error.
 - **end**: the DQC will run all the checkers and will print all the errors to ``stderr``. After the execution, if some error has been found, it will throw a general ``DQCFailedError`` exception.
 - **off**: the DQC will run all the checkers and will print all the errors to ``stderr``. It will not raise any exception at the end of the execution.

**Note:** At the production workflow, the DQC is always set to run in **end** mode.

.. _dqc-profiles-section:

DQC profiles
------------

Description of the profiles
___________________________

The DQC runs over a set of profile files, which are YAML files that define and describe the data that is expected to be found in the FDB. The job of the DQC is to ensure the data complies with what is specified in the profiles.

The DQC profiles contain all the required MARS keys to request data from FDB, as well as some other additional infomration aboutn the expected metadata.

An example of a DQC profile is:

.. literalinclude:: ../../gsv/dqc/profiles/production/ifs-nemo/sfc_hourly_healpix_high.yaml
    :language: yaml

The DQC profiles contain the following information:
 - **date-format**: the format of the date in the profile. This indicates the format in which the time coordinate is encoded and indexed in the MARS keys. There are three possibilities:

   - **date**: the time is encoded with the ``date`` and ``time`` MARS keys.

   - **month** : the time is encoded with the ``month`` and ``year`` MARS keys (used for monthly means).

   - **step**: the ``date`` and ``time`` MARS keys are fixed to the start date of the simulation and the ``step`` key is used to encode the time (not used in the ClimateDT worklow). 

 - **mars-keys**: the MARS keys that specify the expected data. Some of the MARS keys can be updated in the DQCWrapper API. This can be useful, for example for reusing the same profiles for different dates. For more information about MARS keys updating refer to :ref:`dqc-profiles-update-section`

 - **grid**: the name of the grid that is expected in the data. This is used by the ``Spatial Consistency Checker`` to check the grid metadata.

Locating the profiles
_____________________

When setting the DQC, the ``profile_path`` is used to tell the ``DQCWrapper`` where to find the profiles:

.. code-block:: python

    dqc = DQCWrapper(profile_path="path/to/profiles")

The ``DQCWrapper`` will look for all the ``.yaml`` files inside the directory and open them as DQC profiles. If no profile files can be found in the directory a ``DQCMissingProfilesError`` will be raised.

Selecting specific profiles
___________________________

It is possible to **run the DQC over only a set of YAML files** inside ``profile_path`` by using the ``profiles`` argument:

.. code-block:: python

    dqc = DQCWrapper(profile_path="path/to/profiles", profiles=["profile1.yaml", "profile2.yaml"])

This will only consider the files ``profile1.yaml`` and ``profile2.yaml`` inside ``path/to/profiles``.

By default, it is set to ``None`` which means that all the profiles in the directory will be considered. If none of the specified profiles are found, a ``DQCMissingProfilesError`` will be raised.

Excluding profiles
__________________

It is possible also to **exclude specific profiles** by using the ``exclude_profiles`` argument:

.. code-block:: python

    dqc = DQCWrapper(profile_path="path/to/profiles", exclude_profiles=["profile1.yaml", "profile2.yaml"])

This will consider all the YAML files inside ``path/to/profiles`` except ``profile1.yaml`` and ``profile2.yaml``. If after filtering out the files in `exclude_profiles` no profiles can be found, a ``DQCMissingProfilesError`` will be raised.

**Note:** The ``profiles`` and ``exclude_profiles`` arguments are mutually exclusive. If both are used, a ``DQCInvalidProfileSpecificationError`` will be raised.

.. _dqc-profiles-update-section:

Updating MARS keys in the profiles
__________________________________

The MARS keys in the profiles can be updated at runtime when initializing the ``DQCWrapper`` object. This allows the user to use the same profile for different dates, times, expvers, etc.

The syntax for updating the MARS keys is:

.. code-block:: python

    dqc = DQCWrapper(
        profile_path="path/to/profiles",
        date="19910101",
        expver="0001"
    )

This will overwrite the ``date`` and ``expver`` MARS keys in all the profiles.

The MARS key that can be overwritten are: ``expver``, ``date``, ``time``, ``year``, ``month``, ``model``, ``experiment``, ``activity``, ``realization``, ``generation``.

.. code-block:: python

    dqc = DQCWrapper(
        profile_path="path/to/profiles",
        additional_keys={"generation": 1, "stream": "clmn"}
    )

Updating time dimensions in the DQC
___________________________________

The update of the keys related to the time dimension deserve special attention.

The time infomration can be represented with the MARS keys in different ways. In ClimateDT, according to the production FDB schema, the time can be indexed in two different formats:

 - **date**: the time is encoded with the ``date`` and ``time`` MARS keys. This is currently used for hourly and daily data.

 - **month**: the time is encoded with the ``month`` and ``year`` MARS keys. This is currently used for monthly means.


Additionally there is also support for a third date format, although it is not used in the ClimateDT production workflow anymore:

 - **step**: the ``date`` and ``time`` MARS keys are fixed to the start date of the simulation and the ``step`` key represent the time since the start in hours.

Each profile needs to have the date format defined in the ``date-format`` key. Depending on the date format of the profiles, the user have different options to update the time-related keys.


Profiles in date-format
"""""""""""""""""""""""

The user can only update the ``date`` or ``time`` keys (or both). The DQC will update the keys that the user requested through the API and maintain the ones that were not.

.. code-block:: python

    dqc = DQCWrapper(
        profile_path="path/to/profiles",
        date="19910101/to/19910501",
    )

This will overwrite the ``date`` key and use the ``time`` key as it is defined in the profiles.

Profiles in month-format
""""""""""""""""""""""""

In this case there are two opitons.

The user can update the ``month`` and ``year``  keys (or any of those two) directly. The DQC will update the keys that the user requested through the API and maintain the ones that were not.

.. code-block:: python

    dqc = DQCWrapper(
        profile_path="path/to/profiles",
        month="01/to/05",
    )

This will overwrite the ``month`` key and use the ``year`` key as it is defined in the profiles.

Additionally, the user can also update the the ``month`` and ``year`` by specifying ``date`` key. In this case the DQC will omit the ``month`` and ``year`` keys in the profile and compute the new ``month`` and ``year`` keys from the requested ``date`` key.

.. code-block:: python

    dqc = DQCWrapper(
        profile_path="path/to/profiles",
        date="19910101/to/19910131",
    )

This will compute the new ``month`` and ``year`` keys from the provided ``date`` key. In this example, the keys would be ``month: 01`` and ``year: 1991``. The ``time`` can also be requested but it will just be ignored, since the time granularity does not play any role calculating months and years.

This is useful when the user wants to check a mixture of ``hourly/daily`` profiles and ``monthly`` profiels (as it usually happens in the CLiamteDT workflow), as it allows the user to specify a single key list for all the profiles, and the DQC then converts the time-related MARS keys as needed.

In any of the cases, requesting any mixture between ``date`` or ``time`` and ``year`` or ``month`` is not allowed, and will raise a ``DQCInconsistentDateUpdateRequestedError``.  

Limitations of the mixed profiles (submonthly chunks)
"""""""""""""""""""""""""""""""""""""""""""""""""""""

When using the ``date`` key to update the time-related MARS keys, the DQC will identify if each profiles is meant to be ``hourly/daily`` or ``monthly`` and will convert the requested dates into a list of months and years in the later case.

This has some limitations, as not every list of days can be converted in to a pair of month and lists. There are some constraints on the requested dates, to ensure that the list of dates can be correctly converted into a list of months and years:

 - No ``month`` can be incomplete. This means that the chunk to check must be a multiple of a month, and that it must always start at the first day of month.
 - All requested ``years`` must contain the same set of ``months``. It is not possible to specify different months for different years. In a practical scenario, this forbids to for example requesting dates like ``19911201/to/19920131``, since there is no way of representing those days with a pair of ``month`` and ``year`` lists.

The most common scenario in which this may happend, is when the DQC is run over a submonthly chunk, such as ``19910101/to/1991005``.

Allow submonthly chunks
"""""""""""""""""""""""

As the submonthly chunks do not fullfill the constraints above, the DQC cannot check data with mixed profiles in a submonthly chunk.

By default, the DQC will raise a ``DateNotConvertableToMonthlyError`` in these cases, making the DQC fail.

However, from version `2.9.9` on, it is possible to allow the DQC to check submonthly chunks with mixed profiles, by setting the ``allow_submonthly_chunks`` argument to ``True``:

.. code-block:: python

    dqc = DQCWrapper(
        profile_path="path/to/profiles",  # Path with mixed profiles
        date="19910101/to/19910105",
        allow_submonthly_chunks=True
    )

This will detect that the requested dates are not covertable to months and years and therefore skip the ``monthly`` profiles, but will keep checking the ``hourly/daily`` profiles.

The resultm of the profile will be reported as ``SKIPPED`` and no error will be raised. This allows the DQC to keep running even if some profiles cannot be checked due to the submonthly chunk issue.

Automatic generation of profiles
________________________________

When running the DQC within the workflow, the profiles are automatically generated at the ``REMOTE_SETUP`` job. This is done using the information defined in the `Data Portfolio repository <https://earth.bsc.es/gitlab/digital-twins/de_340-2/data-portfolio>`_. This ensure that the profiles are always up-to-date with the most recent Data Portfolio.

The profiles are generated in the experiment directory, in the directory: ``%HPCROOTDIR%/profiles/%MODEL.NAME%``.

Data Availability Checker
-------------------------

The Data Availability Checker ensures that all the expected data is available in the FDB.

The expected data is defined in the DQC profiles. If some message is missing in the FDB the Data Availability Checker will fail. 

The Data Availability Checker does not attempt to read any data from FDB, it only checks if the data is available with a ``fdb-list`` call.

Standard Compliance Checker
---------------------------

The Standard Compliance Checker checks the correctness of various GRIB keys in the data.

Some basic **general keys** are defined in the `standard_compliance_checker.py <https://earth.bsc.es/gitlab/digital-twins/de_340-2/gsv_interface/-/blob/main/gsv/dqc/standard_compliance_checker.py>`_ file  itself. This keys must have the same value for all the ClimateDT data.

Currently, this are the general keys that are checked:

.. literalinclude:: ../../gsv/dqc/standard_compliance_checker.py
    :language: python
    :start-after: STD_KEYS = {
    :end-before: }

This keys are defined in the `STD_KEYS <https://earth.bsc.es/gitlab/digital-twins/de_340-2/gsv_interface/-/blob/main/gsv/dqc/standard_compliance_checker.py#L11>`_ class variable in the ``StandardComplianceChecker`` class.

In addition to those keys, **variable-dependent keys** are also checked. These keys are taken from the ecCodes definitions. Examples of parameter dependent keys are:

 - ``discipline``
 - ``parameterCategory``
 - ``parameterNumber``
 - ``typeOfFirstFixedSurface``
 - ``typeOfStatisticalProcessing``

Spatial Completeness Checker
----------------------------

The Spatial Completeness Checker checks the presence or absence of masked values at the ocean.

Masked values are represented in GRIB with the ``bitMapIndicator`` key. This key can have the following values (check `ecCodes code table 6.0 <https://codes.ecmwf.int/grib/format/grib2/ctables/6/0/>`_):

 - **0**:	A bit map applies to this product and is specified in this Section
 - **1**:	A bit map pre-determined by the originating/generating centre applies to this product and is not specified in this Section
 - **254**:	A bit map defined previously in the same GRIB message applies to this product
 - **255**:	A bit map does not apply to this product

For climateDT data, we wexpect ``bitMapIndicator`` to be **255 for atmospheric variables** and **0 for oceanic variables**.

Atmospheric and oceanic variables are distinguished by the ``levtype`` MARS key:

 - **Atmospheric** if ``levtype`` equals: ``sfc``, ``pl``, ``hl`` or ``sol``.
 - **Oceanic** if ``levtype`` equals: ``o2d`` or ``o3d``.

**Note**: currently, only presence of absence of masked values is checked. The actual correctenss of the mask for the ocean is not checked.

Spatial Consistency Checker
---------------------------

The Spatial Consistency Checker checks the spatial metadata such as the grid type, the grid resolution, etc.

Each grid contains its own set of GRIB keys that need to be checked. Those keys are predefined in the `grid defining files <https://earth.bsc.es/gitlab/digital-twins/de_340-2/gsv_interface/-/tree/main/gsv/dqc/profiles/grids>`_ for each grid.

The set of grid that are recognized by the DQC are defined in the `grid_mapping <https://earth.bsc.es/gitlab/digital-twins/de_340-2/gsv_interface/-/blob/main/gsv/dqc/profiles/config/grid_mapping.yaml>`_ file. This file maps the grid name (as it must appear in the profiles) with the correponsding grid describing file that will be used by the DQC.

For example, the production data at highest resolution is expected to be in **HEALPix H1024 nested** grid. The grid defining file in this case would look like:

.. literalinclude:: ../../gsv/dqc/profiles/grids/healpix_1024_nest.yaml
    :language: yaml

Physical Plausibility Checker
-----------------------------

The Physical Plausibility Checker checks the if the values of the data are physically plausible or not. It does not perform a detailed analysis of the scientific validity (that responsibility is delegated to AQUA), but it checks the values against some basic physical constraints.

Examples of physical constraints that are checked are:

 - **Temperature**: the temperatures cannot be below 0 Kelvin.
 - **Precipitations**: precipitations cannot be negative.
 - **Wind speed**: wind speed modulus cannot be negative.

The boundaries of the variables are defined in the `variables.yaml <https://earth.bsc.es/gitlab/digital-twins/de_340-2/gsv_interface/-/blob/main/gsv/dqc/profiles/config/variables.yaml>`_ file. Each variable is represented by its GRIB paramId and the following associated information:

  - **check_enabled**: Tells the DQC weather this variable should be checked or not. By default all variables have this parameter set to `True`.
  - **short_name**, **long_name**, **units**: Metadata about the variable. This is used for reference and reporting purposes, but do not affect the behaviour of the DQC.
  - **min**, **max**: Optional. If present, they tell the DQC the minimum and/or maximum permitted values for each variable.

An example of an entry in the ``variables.yaml`` file is:

.. code-block:: yaml

   165:
     check_enabled: True
     short_name: 10u
     long_name: 10 metre U wind component
     units: "m s**-1"
     min: -75.0
     max: 75.0

This will tell the DQC that the variable with paramId 165 (10u) must be checked and that the minimum and maximum permitted values are -75.0 and 75.0, respectively. The rest of the metadata just gives context but does not affect the behaviour of the DQC.

Overwriting the default boundaries
__________________________________

It is possible to overwrite the boundaries of the varaibles defined in the `variables.yaml <https://earth.bsc.es/gitlab/digital-twins/de_340-2/gsv_interface/-/blob/main/gsv/dqc/profiles/config/variables.yaml>`_ file. This can be done by defining another ``user_variables.yaml`` and passing it to the ``DQCWrapper`` at  initialization:

.. code-block:: python

    dqc = DQCWrapper(
        profile_path="path/to/profiles",
        variables_config="user_variables.yaml"
    )

The ``DQCWrapper`` will take the old ``variables.yaml`` file and will update the values with the ones defined in the ``user_variables.yaml``. In this way it is possible to change the behaviour of some specific variables while maintaining the behaviour for the rest of them, wihout needing to rewrite them in the ``user_variables.yaml``. This can be used to **disable a variable**, **change the boundaries of a variable** or **add a new variable**.

**Disabling a variable:**

.. code-block:: yaml

   165:
     check_enabled: False
    
This will tell the DQC to not check the 165 parameter.

**Updating boundaries:**

.. code-block:: yaml

   165:
     min: -100.0
     max: 100.0

This will tell the DQC to change the default boundaries of the 165 parameter to -100.0 and 100.0. Note that we don't need to touch other metadata such as ``check_enabled``, as they will be inherited from the default file unless they are explictly overwritten here.

**Adding a new variable:**

.. code-block:: yaml

   170:
     check_enabled: True
     short_name: stl2
     long_name: Soil temperature level 2
     units: "K"
     min: 0.0

This will tell the DQC to also check the 170 parameter with the specified boundaries, in addition to the rest of variables that are already in the original ``variables.yaml``.

DQC Output: log files
---------------------

Structure of the log files
__________________________

The output of the DQC consists in a set of logs that are outputted to the ``stderr``. This logs contain all the information about the status of each one of the messages for each of the different checkers.

All the log messages will start with the following header:

.. code-block:: bash

    <level>:DQC:<proc_id+1>/<n_proc>:<message>

Where ``level`` is the severity level of the message, and ``proc_id`` and ``n_proc`` are the parallelization arguments of the ``DQCWrapper`` that wrote the log. Note that, when running in parallel, all the ``DQCWrapper`` processes will write the lgs to the same file.



DQC reports: Checking the DQC output
____________________________________

Log files from the DQC can be very long and cumbersome to read. Since ``GSV v2.8.0`` there is a tool to scan DQC logs and get useful information about the status of the DQC.

The tool can be executed with the command ``dqc-report``. The tool have different options to set the verbosity of the reports. All available options can be checked with the ``dqc-report --help`` option:

.. code-block:: bash

    >>> dqc-report --help
    usage: dqc-report [-h] [-a] [-e] [-s] log

    positional arguments:
    log

    options:
    -h, --help     show this help message and exit
    -a, --all      report status of all profiles including passing ones.
    -e, --errors   report error messages.
    -s, --summary  report only the summary.


The ``log`` file refers to the Autosubmit error log file. As the ``DQCWrapper`` directs all the log messages to ``stderr``, the results will always appear in the Autosubmit ``.err`` file.

**Note**: The ``dqc-report`` tool can only be used with DQC logs generated with GSV version ``2.8.0`` or higher. Older GSV versions do not comply with the output format needed for the ``dqc-report`` to work.

The basic ``dqc-report`` with any additional argument will print information about failing profiles and processes:

.. code-block:: bash

    >>> dqc-report log.err

This would print something similar to (scroll down to see the full report):

.. raw:: html

   <div style="height: 300px; overflow-y: auto;" onload="this.scrollTop=0">
       <!-- Content of the included HTML -->
       <iframe src="_static/dqc_report_vanilla.html" style="width: 100%; height: 100%; border: none;"></iframe>
   </div>

There are two main pieces of information here: the **short summary for each profile** and the  **individual stastus for each process**.

Short summary for each profile
""""""""""""""""""""""""""""""

This is a short summary to give an overview of which profiles passed and which not. This gives a general status for each profile. The status can be  :green-bold:`PASSED` or :red-bold:`FAILED`. A :green-bold:`PASSED` status for a profile means that all messages in the profile passed all the checkers that were run. A :red-bold:`FAILED` status on hte profile means at least one message in the profile failed at least one of the checkers.

It is possible to only show the short summary with any additional information using the ``-s`` ``--summary`` flag:

.. code-block:: bash

    >>> dqc-report -s log.err

Individual status for each process
""""""""""""""""""""""""""""""""""

After the short summary the individual status for each process are printed (unless the ``-s`` has been setted). The report will print one line per each of the parts in which the profile request was split into for parallelization.

The lines are gropued into blocks by profiles. At the begininng of each profile the general status and the split key (the key used to split hte request) are reported.

Then for each profile, the status of each process is reported. The following informaction can be obtained:

 - ``proc_id`` and ``n_proc``: to differentiate each of the proceses. The ``proc+1`` is offset to go from ``1`` to ``n_proc`` for better readability. 
 - Status of ``process``. Again it can be :green-bold:`PASSED` or :red-bold:`FAILED`.
 - The ``split_key`` and the corresponding value for that partial request. As this is the only key that differs from the rest of processes, in case of some processes only failing, there is a high chance that the error is related to the split key value.
 - List of failed checkers

By default, processes with :green-bold:`PASSED` are not shown to only focus in the :red-bold:`FAILED` ones. It is possible to display all the processes with the ``-a`` (``--all``) flag:

.. code-block:: bash

    >>> dqc-report -a log.err

The result would look similar to this:

.. raw:: html

   <div style="height: 300px; overflow-y: auto;" onload="this.scrollTop=0">
       <!-- Content of the included HTML -->
       <iframe src="_static/dqc_report_all.html" style="width: 100%; height: 100%; border: none;"></iframe>
   </div>

Show error messages
"""""""""""""""""""

So far, only the status of each profile/process has been printed, with some additional information. To get more precise information, it is possible to  print all the ERROR message generated by the DQC during the execution.

This is done with the  ``-e`` (``--errors``) flag. It is also possible to combine this with the previous ``-a`` flag for fully verbose output:

.. code-block:: bash

    >>> dqc-report -ae log.err

This will result in a report similar to this:

.. raw:: html

   <div style="height: 300px; overflow-y: auto;" onload="this.scrollTop=0">
       <!-- Content of the included HTML -->
       <iframe src="_static/dqc_report_ae.html" style="width: 100%; height: 100%; border: none;"></iframe>
   </div>


Integration of the DQC in the ClimateDT workflow
-------------------------------------------------------------

Automatic generation of profiles
________________________________

When running the DQC within the workflow, the profiles are automatically generated at the ``REMOTE_SETUP`` job. This is done using the information defined in the `Data Portfolio repository <https://earth.bsc.es/gitlab/digital-twins/de_340-2/data-portfolio>`_. This ensure that the profiles are always up-to-date with the most recent Data Portfolio.

The profiles are generated with the `generate_profiles.py <https://earth.bsc.es/gitlab/digital-twins/de_340-2/gsv_interface/-/blob/main/gsv/dqc/profiles/scripts/generate_profiles.py>`_ script. The script generates profiles in the experiment directory in: ``%HPCROOTDIR%/profiles/%MODEL.NAME%``, which then is read by the DQC jobs.

DQC jobs: DQC_BASIC and DQC_FULL
________________________________

The DQC is integrated as a job into the CliamteDT workflow and activated by default. The job runs on chunks, just after the SIM job, so the full chunk is checked just after it is generated and before it is read by the rest of the jobs downstream (``OPA``, ``APPS``, etc.).

The DQC is split in two different jobs:

- **DQC_BASIC**: this job runs the checks that are needed for the workflow to keep running. A failure in this job will prevent the ``OPA`` and applications from reading the data.
- **DQC_FULL**: this job runs the full set of checks. A **failure in this job will not stop the worklow**, as no other job depend on it. It is used for the operators to track non-critical erros with the data.


Parallelization of the DQC
__________________________

n_proc and proc_id arguments
""""""""""""""""""""""""""""


The ``DQCWrapper`` allows the user to check only a part of the request on the profile. This feature can be exploited to call different instances of the DQC in parallel, each one with a different part of the original reuqest.

This is achieved with the ``n_proc`` and ``proc_id`` arguments. The `n_proc` argument tells the ``DQCWrapper`` how many times should it split the request from the profile. The ``proc_id`` arguments tells the DQCWrapper which of the ``n_proc`` parts it should check (it must range from 0 to ``n_proc``-1).

For example:

.. code-block:: python

    dqc = DQCWrapper(
        profile_path="path/to/profiles",
        n_proc=4,
        proc_id=0
    )

This will tell the DQCWrapper to divide the request in the profile in 4 parts and to only run the DQC for the first of the parts.

Running DQC in parallel
"""""""""""""""""""""""

The parallelization of the DQC is configured in the workflow runscript for the DQC jobs. It uses Python's ``concurrent.futures`` module to run various DQC processes in parallel. By default it is configured to run in one node, using all the processors in exclusive mode.

Each of the processes initializes the ``DQCWrapper`` object with two additional arguments: ``n_proc`` and ``proc_id``. These arguments are used to split the requests in the DQC profiles.

A simplified example of how this is run in the workflow is:

.. code-block:: python

    with concurrent.futures.ProcessPoolExecutor() as executor:
      futures = executor.map(run_dqc, range(n_proc))
    print(list(futures))


Where ``run_dqc`` is an interface that creates ``DQCWrapper`` object, passes its argument to ``proc_id`` and runs the ``DQCWrapper``.

With this approach, ``n_proc`` instances of the ``DQCWrapper`` are executed simultaneously in different process and each one checks only a part of the request.


Parellel key
""""""""""""

The split of the request is done automatically, taking the MARS key with the higger number of values. This is tyipcally ``param``, ``levelist``, ``time`` or ``date``.

As an example, given request:

.. code-block:: yaml

   class: d1
   dataset: climate-dt
   experiment: ssp3-7.0
   activity: scenariomip
   model: ifs-nemo
   realization: 1
   generation: 1
   stream: clte
   type: fc
   expver: "0001"
   resolution: high
   levtype: sfc
   param: [165, 166, 167, 168]
   date: 20210101/to/20210102
   time: "0000/to/2300/by/0100"

We can check that we have:

 - 4 values for the ``param`` key
 - 2 values for the ``date`` key
 - 24 values for the ``time`` key
 - 1 value for the rest.

In this case, the ``time`` key will be taken as parallelization key.


Automatic dqc-report generation
________________________________

Since workflow version ``5.0.3`` (released on 07-04-2025), the dqc-report is automatically generated at the end of the DQC jobs and printed in the ``.out`` output of the job.

This allows user to quickly check the status of the DQC without needing to run the ``dqc-report`` command manually. The ``dqc-report`` is run with the ``-a`` option.

The full DQC logs can still be found in a different directory called ``dqc_output`` which is created in the experiment directory.

