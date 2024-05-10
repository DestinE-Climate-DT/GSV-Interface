# Changelog

## v1.5.0 (10-05-2024)

## New features
 - DQC Standard Compliance checks all the GRIB codes that define given paramId.

## Bug fixes
 - DQC fix Spatial Consistency Checker crashing

## Testing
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
