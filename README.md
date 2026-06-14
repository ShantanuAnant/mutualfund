<div align="center">

# mutualfund

**A tiny, dependency-light Python client for Indian mutual-fund NAVs.**

[![PyPI](https://img.shields.io/pypi/v/mutualfund.svg)](https://pypi.org/project/mutualfund/)
[![Python versions](https://img.shields.io/pypi/pyversions/mutualfund.svg)](https://pypi.org/project/mutualfund/)
[![CI](https://github.com/ShantanuAnant/mutualfund/actions/workflows/ci.yml/badge.svg)](https://github.com/ShantanuAnant/mutualfund/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

</div>

---

Get the list of fund houses (AMCs) and the latest NAV of every scheme in India,
straight from AMFI's public daily file. No API key, no login, no cookies — one
function call.

```python
import mutualfund as mf

mf.get_nav(119018)          # -> 1186.883  (latest NAV; changes daily)
```

## Why

AMFI publishes a single plain-text file, [`NAVAll.txt`](https://portal.amfiindia.com/spages/NAVAll.txt),
with the latest NAV of every mutual-fund scheme in India (~14,000 rows). It's
free and public, but it's a quirky semicolon-delimited dump where fund houses
and categories appear as bare header lines between the data rows. `mutualfund`
parses all of that for you and hands back clean, typed Python objects.

## Install

```bash
pip install mutualfund
```

The only runtime dependency is [`requests`](https://pypi.org/project/requests/).

## Usage

### List all fund houses (AMCs)

```python
import mutualfund as mf

for amc in mf.get_amcs():
    print(amc.scheme_count, amc.name)
# 357 HDFC Mutual Fund
# 412 SBI Mutual Fund
# ...
```

### Get the latest NAV of a scheme

```python
mf.get_nav(119018)          # -> 1186.883  (latest NAV, or None if unavailable)

scheme = mf.get_scheme(119018)
print(scheme.name)          # "HDFC Large Cap Fund - Growth Option - Direct Plan"
print(scheme.nav, scheme.nav_date)
print(scheme.amc)           # "HDFC Mutual Fund"
print(scheme.category)      # "Large Cap Fund"
```

### All schemes of one fund house

```python
for s in mf.get_schemes("SBI Mutual Fund"):
    print(s.code, s.name, s.nav)
```

### Find a scheme by name

```python
for s in mf.search("Nifty 50 Index"):
    print(s.code, s.name, s.nav)
```

### Reusable client

The module-level helpers share one cached download. For isolated state (or to
control refreshing yourself), use the client directly:

```python
from mutualfund import AMFIClient

client = AMFIClient()
schemes = client.schemes()          # downloads + parses once, then cached
fresh   = client.schemes(refresh=True)   # force a new download
```

Every helper also accepts `refresh=True`:

```python
mf.get_nav(119018, refresh=True)
```

## The `Scheme` object

| Field | Type | Description |
|---|---|---|
| `code` | `int` | AMFI scheme code |
| `name` | `str` | Full scheme name (plan + option) |
| `amc` | `str` | Fund house, e.g. `"HDFC Mutual Fund"` |
| `nav` | `float \| None` | Latest net asset value |
| `nav_date` | `date \| None` | Date the NAV applies to |
| `isin_growth` | `str` | ISIN (Growth / IDCW-Payout) |
| `isin_reinvestment` | `str` | ISIN (IDCW-Reinvestment) |
| `category` | `str` | AMFI category, e.g. `"Large Cap Fund"` |
| `structure` | `str` | `"open"`, `"close"` or `"interval"` |
| `scheme_type` | `str` | `"equity"`, `"debt"`, `"hybrid"`, `"index"`, ... |

A missing NAV or date is `None` — never a silent zero or an exception.

## Scope

This package does **one thing**: AMC names and scheme NAVs from AMFI's daily
file. It deliberately does **not** scrape portfolio holdings, transaction data,
or anything behind a login.

## Limitations & disclaimer

- **NAVs are end-of-day**, as published by AMFI — not live/intraday prices.
- The data comes from AMFI's public file; this project re-publishes it as-is and
  makes no guarantee of accuracy or availability.
- **Not investment advice.** This is a data-access tool, nothing more.

## Development

```bash
pip install -e ".[dev]"
pytest
```

Tests run fully offline against a small bundled fixture — no network needed.

## License

MIT — see [LICENSE](LICENSE).
