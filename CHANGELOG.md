# Changelog

All notable changes to `mutualfund` are documented here. This project follows
[Semantic Versioning](https://semver.org/).

## [0.1.0]

### Added
- Initial release.
- `get_amcs()` — list of fund houses with scheme counts.
- `get_schemes(amc=None)` — all schemes (optionally one AMC) with latest NAV.
- `get_scheme(code)` / `get_nav(code)` — single-scheme lookup.
- `search(query)` — find schemes by name.
- `AMFIClient` for explicit, reusable, cached access.
- `Scheme` and `AMC` typed dataclasses; ships `py.typed`.
