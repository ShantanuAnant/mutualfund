# Changelog

All notable changes to `mutualfund` are documented here. This project follows
[Semantic Versioning](https://semver.org/).

## [0.1.0]

### Added
- Initial release.

NAV (from AMFI's `NAVAll.txt`):
- `get_amcs()` — list of fund houses with scheme counts.
- `get_schemes(amc=None)` — all schemes (optionally one AMC) with latest NAV.
- `get_scheme(code)` / `get_nav(code)` — single-scheme lookup.
- `search(query)` — find schemes by name.
- `AMFIClient` for explicit, reusable, cached access.

AMC master profiles (from AMFI's member pages):
- `get_amc_members()` — every fund house with its AMFI id.
- `get_amc_profile(id_or_name)` — full profile: SEBI reg id, set-up /
  incorporation dates, sponsors, trustee company, trustees, directors, key
  personnel, contacts, auditors, custodians, registrar, mobile apps and
  social media.
- `AMFIMembersClient` for explicit access.

- Typed dataclasses (`Scheme`, `AMC`, `AMCMember`, `AMCProfile`, `MobileApp`,
  `SocialLink`); ships `py.typed`.
