# Changelog

## 0.0.8

### Breaking changes

- Drop support for Python 3.10 (end-of-life); Python 3.11 to 3.14 are supported and tested ([#115](https://github.com/observingClouds/ecmwfspec/pull/115))

### Improvements

- Support zarr-python 3 and remove the `xarray<=2024.11.0` pin ([#120](https://github.com/observingClouds/ecmwfspec/pull/120))

### Fixes

- `ECFileSystem` accepts the `asynchronous`/`loop` options passed by zarr-python 3 ([#120](https://github.com/observingClouds/ecmwfspec/pull/120))
- A file that cannot be retrieved no longer aborts the retrieval of the other queued files; files the listing shows to be absent (e.g. zarr's optional `.zgroup`/`.zattrs`/`.zmetadata` probes) are skipped without an `ecp` call and logged at debug level ([#120](https://github.com/observingClouds/ecmwfspec/pull/120))
- Fix a possible hang when waiting for queued retrievals ([#120](https://github.com/observingClouds/ecmwfspec/pull/120))
- Fix listing `ectmp` directories, which raised "can't combine incompatible UPath protocols" ([#121](https://github.com/observingClouds/ecmwfspec/pull/121))
- Remove a debug `print` of the local cache path on every file open ([#124](https://github.com/observingClouds/ecmwfspec/pull/124))
- Report the file size in `ls`/`info`/`size` instead of the number of listing columns (always 9) ([#122](https://github.com/observingClouds/ecmwfspec/pull/122))

### Documentation

- Use `ec:///` URLs in the README examples; `ec:/path` is opened as a local file path ([#123](https://github.com/observingClouds/ecmwfspec/pull/123))

### Maintenance

- Change Dependabot update interval to quarterly ([#108](https://github.com/observingClouds/ecmwfspec/pull/108))
- Run pre-commit autoupdate only quarterly ([#109](https://github.com/observingClouds/ecmwfspec/pull/109))

### Dependencies

- `[pytest](https://github.com/pytest-dev/pytest)`: 9.0.3 → 9.1.1 ([#94](https://github.com/observingClouds/ecmwfspec/pull/94))
- `[actions/checkout](https://github.com/actions/checkout)`: 6 → 7 ([#97](https://github.com/observingClouds/ecmwfspec/pull/97))
- `[pygments](https://github.com/pygments/pygments)`: 2.19.2 → 2.20.0 ([#99](https://github.com/observingClouds/ecmwfspec/pull/99))
- `[dask](https://github.com/dask/dask)`: 2026.3.0 → 2026.8.0 ([#102](https://github.com/observingClouds/ecmwfspec/pull/102), [#111](https://github.com/observingClouds/ecmwfspec/pull/111))
- `pre-commit`: 4.6.0 → 4.6.2 ([#110](https://github.com/observingClouds/ecmwfspec/pull/110))
- `[fsspec](https://github.com/fsspec/filesystem_spec)`: 2026.4.0 → 2026.9.0 ([#112](https://github.com/observingClouds/ecmwfspec/pull/112))
- `[certifi](https://github.com/certifi/python-certifi)`: 2026.1.4 → 2026.10.19 ([#114](https://github.com/observingClouds/ecmwfspec/pull/114))
- `[virtualenv](https://github.com/pypa/virtualenv)`: 20.39.0 → 21.14.13 ([#117](https://github.com/observingClouds/ecmwfspec/pull/117))
- `[filelock](https://github.com/tox-dev/filelock)`: 3.24.3 → 4.3.0 ([#118](https://github.com/observingClouds/ecmwfspec/pull/118))

## 0.0.7
- Add option to retrieve files in tape order. [#53](https://github.com/observingClouds/ecmwfspec/pull/53)
- Move test dependencies to development group. [#58](https://github.com/observingClouds/ecmwfspec/pull/58)
- Ensure locked versions of dependencies in CI. [#68](https://github.com/observingClouds/ecmwfspec/pull/68)
- Make dependabot use uv environment. [#69](https://github.com/observingClouds/ecmwfspec/pull/69)
- Add changelog entries automatically to dependabot updates. [#74](https://github.com/observingClouds/ecmwfspec/pull/74)

### Dependencies

- `[dask](https://github.com/dask/dask)`: 2026.1.2 → 2026.3.0 ([#76](https://github.com/observingClouds/ecmwfspec/pull/76))
- `[pytest-cov](https://github.com/pytest-dev/pytest-cov)`: 7.0.0 → 7.1.0 ([#78](https://github.com/observingClouds/ecmwfspec/pull/78))
- `pytest`: 9.0.2 → 9.0.3 ([#81](https://github.com/observingClouds/ecmwfspec/pull/81))
- `[pre-commit](https://github.com/pre-commit/pre-commit)`: 4.5.1 → 4.6.0 ([#83](https://github.com/observingClouds/ecmwfspec/pull/83))
- `[fsspec](https://github.com/fsspec/filesystem_spec)`: 2026.2.0 → 2026.4.0 ([#84](https://github.com/observingClouds/ecmwfspec/pull/84))

## 0.0.6
- Add `peek` method. [#35](https://github.com/observingClouds/ecmwfspec/pull/35)

## 0.0.5
- Add functionality to get owner name via `UPath(path).owner` [#33](https://github.com/observingClouds/ecmwfspec/pull/33)

## 0.0.4
- Fix listing of files in CWD in recursive mode [#29](https://github.com/observingClouds/ecmwfspec/pull/29)
- Use uv as package manager to reduce CI times [#32](https://github.com/observingClouds/ecmwfspec/pull/32)

## 0.0.3
- Fix CI: sunsetting mambaforge [#26](https://github.com/observingClouds/ecmwfspec/pull/26)
- Fix registration of ectmp file protocol [#22](https://github.com/observingClouds/ecmwfspec/pull/22)
- Enable file listing cache for ectmp [#22](https://github.com/observingClouds/ecmwfspec/pull/22)
- Dependebot version update of fsspec [#21](https://github.com/observingClouds/ecmwfspec/pull/21)
- Fix pre-commit docformatter hook [#19](https://github.com/observingClouds/ecmwfspec/pull/19)
- Add caching of file listings for faster look-ups [#18](https://github.com/observingClouds/ecmwfspec/pull/18)
- Add support for recursive file listings (`ls -R`) [#18](https://github.com/observingClouds/ecmwfspec/pull/18)
- Fix `isdir()` function call [#15](https://github.com/observingClouds/ecmwfspec/pull/15)
- Add UPath support for ec-protocol [#15](https://github.com/observingClouds/ecmwfspec/pull/15)
- Raise specific errors when `ls` fails due to PermissionError or FileNotFoundError [#15](https://github.com/observingClouds/ecmwfspec/pull/15)

## 0.0.2
- Add support for `ectmp` file paths [#2](https://github.com/observingClouds/ecmwfspec/issues/2)
- Fix file listing when using additional flags [#9](https://github.com/observingClouds/ecmwfspec/issues/9)
- Fix incorrect caching if cache directory is given as absolute path [#10](https://github.com/observingClouds/ecmwfspec/issues/10)
- Fix some warnings in test suite. [#11](https://github.com/observingClouds/ecmwfspec/issues/11)
- Fix ec_cache for `ectmp` file protocol [#12](https://github.com/observingClouds/ecmwfspec/issues/12)

## 0.0.1
- Initial release
