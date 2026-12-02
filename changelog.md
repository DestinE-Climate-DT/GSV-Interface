# Changelog

## 2.19.0 (02-12-2026)

### New features
 - Add earthkit-fdb and earthkit-polytope engines.
 - Add varaibles from portfolio v2.2.2` to GSV and DQC databases.
 - Add DQC support for al zoom levels from 0 to 10.

### Miscellaneous
 - Add scrip to verify compatibility with a given MRDP version.


## 2.18.0 (17-09-2026)

### New features
 - Add support for Leonardo databridge connection through Polytope.
 - 
## 2.17.0 (05-08-2026)

### New variables

 - Add support for all potential variables included in Phase 3.

## 2.16.0 (18-06-2026)

### Environmenty
 - Change healpy dependency for astropy-healpix

### License
 - Change License from GPLv2 to Apache 2.0


## 2.15.0 (05-05-2026)

### Licensing
 - Switch License from Apache 2.0 to GPLv2

## 2.14.0 (17-12-2025)

### New features
 - Add support for Maestro engine

## 2.13.2 (03-12-2025)

### Bug fixes
 - DQC: Change boundary for avg_tcc (`235288`) from `1e-6` ti `1e-3`.

## 2.13.1 (28-08-2025)

### Bug fixes
 - Add sot (260360) and avg_sot (235094) to shortname_to_paramid database and DQC database.

## 2.13.0 (04-08-2025)

### New features
 - Support reading from the Marenostrum5 databridge by setting engine="polytope" and source="mn5".

### Testing
 - Cover polytope testing in both bridge (only tested from local environment)

## 2.12.0 (16-07-2025)

### New features
 - Support automatic profile generation from Data Portfolio 2.0.0 and newer
 - Maintain backwards compatibility with Data Portfolio 1.x and 0.x versions.

## 2.11.0 (04-07-2025)

### Environment
 - Upgrade dependency `pyfdb` to `==0.1.2`
 - Upgrade dependency `smmregrid` to `>=0.1.1`.
 - Add dependency of `packaging` (used for testing).

### Testing
 - Remove legacy ecCodes definitions reading in DQC tests.
 - Add test for conservative interpoaltion in ocean with `REMAP_AREA_MIN=0.5`.
 - Add logic to test interpolation with `REMAP_AREA_MIN=0.5` or `REMAP_AREA_MIN=0.0` depending on the `smmregrid` version.

### Miscelaneous
 - Add new external testing file `avg_sithick_r360x180_con_remap_area_05.nc`
 - Test it locally with libraries from MARS version `7.0.2.8`


## 2.10.0 (11-05-2025)

### New features
 - DQC allows the workflow to run in submonthly chunk with the `allow_submonthly_chunks`. Monthly profiles are set to status is `SKIPPED`.
 - DQC report can correctly recognise `6-hourly` profiles.
 - DQC report can correctly recognise `SKIPPED` profiels.
 - Added `portfolio` and `configuration` infomration in the header of automatically generated profiles.
 - DQC Physical plausibility can now check lower_treshold (require at least one value above lower_treshold) in addition to max and min boundaries.
 - DQC Physical Plausibility: Apply lower treshold of 1.0 to total cloud cover variables, to ensure they are not outputed in 0-1 units (expected 0-100).

### Bug fixes
 - Fix DQC report missreporting split values when they contain more than one element.

### Tests
 - Improve testing for automatic profile generation.
 - Cover full and reduced portfolios in the tests.
 - Cover lower_treshoild feature in tests.


## 2.9.8 (30-04-2025)

### Bug fixes
 - Fix profile generator failing with 6-hourly profiles.
 - DQC report can receive arguments from API in addition to command-line.
 - Minor improvmenets in DQC log.


## 2.9.7 (19-03-2025)

### Bug fixes
 - GSVRetriever `check_messages_in_fdb` can now handle `clte` messages where `fdb-list` reports `month` and `year` as MARS keys, in addition to the rest expected keys.


## 2.9.6 (06-03-2025)

### Bug fixes
 - Add variable attributes and experiment related metadata to derived variables.


## 2.9.5 (21-02-2025)

### Metadata
 - Add experiment related metadata to DataArrays: `class`, `dataset`, `experiment`, `activity`, `model`, `realization`, `generation`, `type`, `stream`, `resolution`, `expver`, `levtype`.


## 2.9.4 (13-02-2025)

### Bug fixes
 - DQC: Update all the physical plausibility boundaries for temperature, cloud cover, humidity, wind, radiation and precipitation variables.

## 2.9.3 (12-02-2025)

### Bug fixes
 - DQC: Fix destinE params crashing Standard Compliance (disable hard checks on GRIB paramId metadta).
 - DQC: dqc-report shows a warning if DQC failed due to time limit.


## 2.9.2 (30-01-2025)

### Bug fixes
 - DQC: Remove max boundary of 100.0 for monthly relative humidity (avg_r, 235157)
 - Ensure all exceptions are initialized with the parent class `__init__`.

## 2.9.1 (24-01-2025)

### Environment
 - Set `pyfdb` back to `0.0.3` to fix compatibility issues.

### Distribution
 - Version not available in PyPI, since `pyfdb/0.0.3` is not available.

## 2.9.0 (17-01-2025)

### New features
 - Support Data Portfolio v1.2.0 with `omit-resolutions` syntax.
 - Support reading derived variables based on varaibles on FDB.
 - Include `100si` (228249) and `ws` (10) as derived variables.
 - Support user defined definitions for derived variables.

### Bug fixes
 - Fix GSVInterpolator crashing when requesting conservative interpolation from HEALPix.
 - Differentiate atmospheric and oceanic variables by checking absence of presence of mask for GSVInterpolator.

### Testing
 - Cover profile generation on unit tests.
 - Cover derived varaibles on unit tests.
 - Cover nearest negighbor and conservative interpolation in unit tests.

### Environment
 - Update `smmregrid` to version `0.1.0`
 - Update `pyfdb` to version `0.1.1`

### Distribution
 - Release package on PyPI
 - Add Apache 2.0 License

## v2.8.4 (18-12-2024)

### Bug fixes
 - Fix typo in paramId for `avg_2d` from 236168 to 235168 in DQC database.

## v2.8.3 (12-12-2024)

### Bug fixes
 - Fix typo in paramId for `avg_tcc` from 235228 to 235288.

## v2.8.2 (28-11-2024)

### Bug fixes
 - MARS key `generation` can be updated at `DQCWrapper` initialization.
 - Checking of GRIB key `tablesVersion` is disabled in Standard Compliance Checker
 - All params from Destione Phase 2 portfolio are recognized by the DQC.
 - Default shortname_to_paramid mapping updated with short names changes in ecCodes 2.39.0.

## v2.8.1 (22-11-2024)

### Bug fixes
 - Remove repeated error messages in `dqc-report`.
 - Fix regex capture of split key value pair in `dqc-report`.
 - Group error messages by profiles in `dqc-report`.

### Docs
 - Document usage of `dqc-report` and add a bunch of examples.

## v2.8.0 (21-11-2024)

### New features
 - DQC can be called with `date`/`time` on `month`/`year` profiles, and the DQC will handle the update and conversion of dates.
 - Add requests util to convert `date`/`time` requests to `month`/`year` requests and viceversa.
 - Profiles are generated with `date`/`time` or `month`/`year` based on the frequency of the profile, not on the type of portfolio (production/reduced).
 - Create `dqc-report` tool to scan Autosubmit logs from the DQC for extracting useful information.

### Bug fixes
 - DQC profiles reflect the real grid in the `grid` key.

### Docs
 - Create new GGSV Interface docs based on Sphinx.


## v2.7.2 (15-11-2024)

### Bug fixes
 - Fix bug for variables requested as integer paramID being filtering out in the resulting dataset.

### Testing
 - Reduce the amount of data needed to run the tests.


## v2.7.1 (22-10-2024)

### Changes
 - Processed variables features is disabled by default to maintain backwards compatibility


## v2.7.0 (18-10-2024)

### New features
 - Support reading derved variables

### Bug fixes
 - Fix bugs with exceptions not being called with the correct parameters.

## v2.6.1 (07-10-2024)

### Bug fixes
 - Add all Phase2 variables to DQC database

## v2.6.0 (06-09-2024)

### Requirements
 - Lower minimum Python version to 3.8

## v2.5.1 (30-08-2024)

### Bug fixes
 - DQC: Remove false positive causing checks on empty data section (Physical Plausibility)

## v2.5.0 (25-07-2024)

### New features
 - DQC: Add option to exclude specific profiles from `profile_path` with `exclude_profiles`.
 - DQC fails by default if no profile is found in `profile_path`. This feature option can be disable by setting `missing_profiles_ok: True`.

### Bug fixes
 - `generate_profiles.py` validates the input for `profile_path` with several checks, to avoid deleting unwanted files.
 - Coordinate `time` can also be taken as parallelization key for the DQC.

## v2.4.0 (19-07-2024)

### New features
 - Allow `generate_profiles.py` to be called with a local Data-Portfolio repository.


## v2.3.0 (17-07-2024)

### New features
 - Enable DQC to individually switch variables on and off for physical plausibility
 - Add option for running `automate_profiles.py`

### Miscellaneous
 - Update DQC profiles to Data Portfolio v0.0.4

## v2.2.0 (11-07-2024)

### New features
 - Enable DQC to run on `clmn` stream monthly means (with `year` and `month` keys instead of `date` and `time`)

### Bug fixes
 - Fix DQC constant field detector raising false positives.

### Miscellaneous
 - Update DQC profiles to Data Portfolio v0.0.3

## v2.1.0 (09-07-2024)

### New features
 - Add automatically generated profiles based on Data Portfolio repository

### Bug fixes
 - Fix DQC false positive on empty data section


## v2.0.5 (27-06-2024)

### New features
 - DQC detects empty data section and globally constant fields.
 - Add DQC grid profiles for regular_ll 1 deg

### Bug fixes
 - Fix DQC additional keys feature not working

### Styling
 - Improve comments on DQC profiles


## v2.0.4 (20-06-2024)

### Tests
 - Fix Lumi databridge paths to new /appl/ path

## v2.0.3 (17-06-2024)

### Miscelaneous
 - Disable variable `2d` from DQC profiles for ICON


## v2.0.2 (12-06-2024)

### Miscelaneous
 - All enabled DQC checks raise errors and make the job fail.

## v2.0.1 (12-06-2024)

### Bug fixes
 - Change grid of lowres o3d profile from healpix-standard to healpix-lowres

## v2.0.0 (12-06-2024)

### New features
 - Support swithing between FDB retrieval or Polytope retrieval via the `engine` key.
 - Support writting directly in GRIB files via the `output_type` key.
 - Allow `DQC` to run in parallel with multiprocessing.

### Software design
 - Factor out the `engine` module for retrieving GRIB message from different sources.
 - Factor out the `GSVDecoder` module for converting GRIB messages into `xarray` objets.
 - Factor out the `GSVInterpoaltor` module for interpolation features.
 - Factor out the `logger` module to handle the log messages.:q

## v1.5.2 (27-05-2024)

### Bug fixes
 - Fix error when decoding of step "0s"
 - Fix AttributeError in FDBException, when DQC does not find any GRIB message

### Testing
 - Tests related to databridge retrieval are skipped in machines other than Lumi.

## v1.5.1 (10-05-2024)

### Bug fixes
 - DQC remove lowres profiles for ifs-nemo sfc daily to avoid testing suite failing.

## v1.5.0 (10-05-2024)

### New features
 - DQC Standard Compliance checks all the GRIB codes that define given paramId.

### Bug fixes
 - DQC fix Spatial Consistency Checker crashing

### Testing
 - Add unit tests for DQC runs.

## v1.4.0 (26-04-2024)

### New features
 - DQC can be used to check randomly picked messages with `sample_length`

### Deprecated
 - DQC key `halt` is no more supported. `halt_mode=always/end/off` needs to be used. 

## v1.3.0 (23-04-2024)

### New features
 - Add support for eORCA025 U, V and T grids.

### Bug fixes
 - Improve DQC output when only DataAvailableChecker is enabled.
 - Remove automatic upperization of `MODEL` MARS key in DQC.

### Environment
 - `smmregrid` is now imported as an external library.

## v1.2.0 (08-04-2024)

### New features
 - Add DQC profiles for IFS-NEMO intermediate resolution simulations
 - Change default versions of `ecCodes` and `FDB` in `load_modules_lumi.sh`
 - Create Sphinx automatic documentation configuration files.


## v1.1.1 (22-03-2024)

### Bug fixes
 - DQC does not data if only `DataAvailableChecker` is enabled.
 - Fix DEBUG messages not being shown in `DataAvailableChecker`

## v1.1.0 (20-03-2024)

### New features
 - Add `StreamMessageIterator` which supports reading from databridge.

### Bug fixes
 - Improve DQC profiles for IFS-FESOM and ICON models.
 - Fix DQC sample_length feature not working properly.
 - Add `sfc` variables `z` and `lsm` to IFS profiles. 

## v1.0.0 (26-02-2024)

### Packaging note
 - Very similar to `v0.15.0`, tagged as first stable version.

### Bug fixes
 - Adapt the DQC profiles to allow checking ICON data.

## v0.15.0 (23-02-2024)

### New features
 - Add postprocessing `fixer` module to fix encoding problems in the
 original GRIB messages (like unit missmatch).
 - DQC can catch messages listed by fdb-list but not read by
 fdb-read.
.
### Bug fixes
 - Fix DQC crashing due to `profile_path` not correctly stored
 in DQCWrapper object.

### Miscelaneous
 - Add DQC running script example and dqc log-exploring functions

## v0.14.2 (12-02-2024)

### New features
 - Allow different models to have different DQC profiles.

## v0.14.01 (08-02-2024)

### New features
 - GSV version number is reported at the beginning of DQC logs.
 - Improve physical plausibility tests
 - Realization key can be dynamically updated from the DQCWrapper API.


## v0.14.0 (01-02-2024)

### API breaking
 - Drop `valid_time` coordinate in output dataset.
 - Coordinate `valid_time` can be reported by passing an arugment to `GSVRetriever().request_data(report_valid_time=True)`.

### New features
 - DQC can halt mode "end" allows running though all messages and raising an error at the end if something did go wrong.

### Bug fixes
 - Explicitly add timestep /by/0100 to hourly data profiles.


## v0.13.0 (26-01-2024)

### New features
 - Add first version of the `dqc` module.

## v0.12.0 (22-01-2014)

### API breaking changes
 - Remove and mantained `monitor` module.

### Bug fixes
 - Time decoding of accumulated/averaged fields: `time` matches requested time (FDB reference datetime), and `valid_time` matches end of accumulation period.


## v0.11.2 (16-01-2024)

### Bug fixes
 - Added support for `eORCA12_T`, `eORCA12_V` and `eORCA12_W` grids.
 - Request with no data found through a cuso `MissingGSVMessageError` instead of `StopIteration`


## v0.11.1 (20-12-2023)

### Bug fixes
 - Fix several GSV calls duplicating logging handlers.
 - Area selection is only reported when requested.
 - GRIB messages without `step` key can be decoded.
 - Attribute `GRIB_param` is changed to `GRIB_paramId`

### Environment
 - Default dependencies in `load_modules_lumi` updated to newest stack.
   - `ecCodes/2.33.0-cpeCray.23.03`
   - `fdb/5.11.94-cpeCray-23.03`
   - `metkit/1.11.0-cpeCray-23.03`
   - `eckit/1.25.0-cpeCray-23.03`
   - `python-climatedt/3.11.7-cpeCray-23.03`

## v0.11.0 (29-11-2023)


### New features
 - Users can specify their own shortname defintions in `GSVRetriever.request_data()`, through the `definitions` argument.
 - Improve logging messages

### API breaking changes
 - Logging level must be specified when initializing GSVRetriever, not at data request. (Old API still working but will be removed in future releases.) 


## v0.10.0 (15-11-2023)

### API breaking changes
 - Argument `verbose` on `GSVRetriever.request_data` is no longer supported. Verbosity is controlled with new argument `logging_level` which can take the standard Python logging levels of `DEBUG`, `INFO`, `WARNING`, `ERROR` and `CRITICAL`.

### New features
 - New production FDB schema keys included.
 - Support for implicit requests of `month` and `year` keys.

### Bug fixes
 - Implicit request of `date` with a step of 0 days raises an `InvalidDateError` at check time, to avoid an infinite loop at processing time.
 - Implicit request of `time` with a step of 0 minutes raises an `InvalidTimeError` at check time, to avoid an infinite loop
 at processing time.


## v0.9.0 (13-11-2023)

### New features
 - Add module `gsv.monitor` to scan content on activa FDBs.

### Bug fixes
 - Add support for more IFS-NEMO variables

## v0.8.1 (06-11-2023)

### New features
 - Extend list of recognised short names to cover all variables outputed with multIO.
 - Add support for new MARS keys: `activity`, `experiment`, `generation`, `model`, `realization`, `resolution`, `requency`, `direction`, `year`, `model`.
  - Added optional argument `verbose` to `GSVRetriever.request_data` to disable message logging ("Correctly decoded ...")


### Bug fixes
 - `step` key is now optional. Requests without step do not raise errors.
 - Missing `GRID_DEFINITION_PATH` environment variable does not cause `gsv` to fail at import time.

## v0.8.0 (19-10-2023)

### New features
 - Support for decoding HEALPix grid.

### Environment
 - Update to `ecCodes/2.32.0` with HEALPix support.
 - Use modules on new LUMI software stack (23.03)


## v0.7.0 (27-09-2023)

### New features
 - Rectangular regions can be selected through the `area` region.

### Bug fixes
 - Unknown types of level can be read with a generic `LevelReader`

## v0.6.0 (08-09-2023)

### New features

### New features
 - NEMO levels are now returned in meters from surface instead of just the NEMO model level number.
 - Vertical coordinates now have `units` attribute.
 - Added support for `levtype`: `pl` (IFS pressure levels), `sfc` (Atmosferic 2D variables), `o3d` (NEMO 3D variables), `02d` (NEMO 2D varialbes).


### Bug fixes
 - Vertical coordinate is renamed as `level` instead of `height`.
 - NEMO 2D data no longer has vertical dimension
 - Added attributes `standard_name`, `long_name` and `units` to variables.

## v0.5.1 (30-08-2023)

### Bug fixes
 - Fix attribute list getting bigger with every message.

### New features
 - Add support for more short names: `mcc`, `hcc`, `lcc`, `blh`, `chnk`, `e`, `q` and `tprate`.


## v0.5.0 (04-08-2023)

### Performance improvements
 - Big speed improvement by doing time axis concatennation only once.

### Bug fixes
- Fix some missing trivial keys in request raising errors at message checking.

## v0.4.3 (27-07-2023)

### Bug fixes
 - Requests with `levtype` values different to `sfc` and `pl` no longer raise errors.
 - Initial FDB message checking is disabled for performance improvement.


## v0.4.2 (07-07-2023)

### New features
 - Add function to calculate convert "valid_time based" requests into "step based" requests.

### Bug fixes
 - `check_messages_in_fdb` will raise `MissingKeyError` when requests are missing keys.


## v0.4.1 (29-06-2023)


### Bug fixes
 - Add support for requesting all `short names` present in `fdb-long` (experiment `hz9n`).
 - Add new MARS key `anoffset`.
 - Missing environment variable `GRID_DEFINITION_PATH` does not crash in import but only when trying to compute coordinates of unstructured grid.
  - `GSVRetriever.check_messages_in_fdb` keyword argument `process_request` now defaults to `true`

### Environment
 - Default `FDB` database changed to `fdb-long` (4 years of hourly data). `load_modules_lumi.sh` automatically sets `FDB5_CONFIG_FILE` to point to `fdb-long`.


## v0.4.0 (23-06-2023)

### New features
 - Add support for certain unstructured gris, reading coordinates from precomputed files.
- Add support for `tco79`, `tco399`, `tco1279`, `tco2559` and `eORCA1`.

### Performance improvements
 - Method `check_messages_in_fdb` checks only number of matching messages in FDB to boost chehck speed.

### Bug fixes
 - MARS key `anoffset` added to the recognised keys.

### Environment
 - Tests can be run in Lumi with `pytest` by other users.


## v0.3.1 (12-06-2023)

### Bug fixes
 - `gsv` can correctly read lon/lat data with latitudes ordered either southwards or northwards.


## v0.3.0 (07-06-2023)

### API breaking changes
 - Remove "old API" for interpolation (parse grid and method as arguments to `request_data`). Deprecated since version `0.2.0`.

### New features
 - Simulated datetime can be decoded using `date`, `time` and `step`.
 - Add support for MARS keys `domain`, `class`, `type`, `stream` and `expver`.
 - Add support for implcit request of MARS key `step`.

### Bug fixes
 - Unknown GRIB `param` number do not raise errors
 - Unknown variables can be interpolated.
 

## v0.2.2 (25-05-2023)

### Bug fixes
 - Resolution of lonlat grid is automatically detected.

### Environment
 - All dependencies working on Lumi project 465000454.

### Packaging
 - Package `gsv` can be installed though pip.
 
### Styling
 - Refactor modules `grids` and `requests`.

## v0.2.1 (16-05-2023)

### Bug fixes
 - Retrieval of `pl` variables does not raise errors.
 - Retrieval of variable `tp` does not raise errors.

### Environment
 - FDB has been ported to new Lumi project


## v0.2.0 (21-04-2023)

### API breaking changes
 - Output grid and interpolation method are **parsed through request** and not as method arguments (see [GSV request syntax](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/GSV-request-syntax))
 - Output grid is specified by **resolution** along lon and lat dimensions **in degrees**, and not as number os points along lon and lat dimensions.

### New features
 - **Variables** can be requested with GRIB shortnames or GRIB2 codes.
 - **Dates** and **times** can be requested implicitly, with MARS-like syntax, e.g. "20050401/to/20050405/by/2"
 - Requested messages are **checked to be in FDB** before trying to retrive data.

 ### Bug fixes
 - 3D varaible **dimension** order is standarized to ("time", "height", "lat", "lon").
 - 2D variable are returned **without height dimension singleton**.


## v0.1.0 (22-03-2023)

### New features

 - Retrieve GRIB messages from `FDB` using `pyfdb`
 - Decode GRIB messages into `xarray` Datasets using `eccodes-python`
 - Interpolate from source grid to regular LonLat grid of any resolution.
