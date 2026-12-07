# Changelog

All notable changes to django-naija-geo are listed here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [semantic versioning](https://semver.org/).

## [Unreleased]

### Added

- A Changelog link on the PyPI project page.

## [0.1.1] - 2026-12-07

### Changed

- Releases are now built and published to PyPI by GitHub Actions when a version tag is pushed. The tests run on every supported Django and Python combination first.
- The README has test-status and PyPI version badges.

## [0.1.0] - 2026-12-06

First release.

### Added

- `State`, `LGA` and `Ward` models with INEC codes: 37 states (including the FCT), 774 LGAs and 8,809 wards. Each state has its capital and geopolitical zone, and 725 LGAs have coordinates.
- The `load_naija_geo` management command, which loads the bundled dataset. It's safe to re-run, and `--no-wards` loads states and LGAs only.
- `NigerianAddress`, an abstract model that adds state, LGA and ward foreign keys to your own model.
- `ChainedLocationMixin` for forms, which links state → LGA → ward dropdowns without jQuery. It rejects a tampered POST, such as an LGA from a different state, and works in the Django admin, including inlines.
- `LocationForm`, a ready-made form for when you don't need a model.
- JSON endpoints at `states/`, `lgas/?state=<id>` and `wards/?lga=<id>` for React, Vue or mobile frontends.
- Admin pages for all three models.
- Support for Django 4.2, 5.2, 6.0 and 6.1 on Python 3.10 to 3.14.

[Unreleased]: https://github.com/lesley-ayemi/django-naija-geo/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/lesley-ayemi/django-naija-geo/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/lesley-ayemi/django-naija-geo/releases/tag/v0.1.0
