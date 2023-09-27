# Changelog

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
