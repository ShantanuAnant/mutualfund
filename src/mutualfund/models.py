"""Typed containers returned by :mod:`mutualfund`."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date as _date
from typing import Optional


@dataclass(frozen=True)
class Scheme:
    """A single mutual-fund scheme and its latest published NAV.

    All values come from AMFI's daily ``NAVAll.txt`` file.
    """

    code: int                       # AMFI scheme code, e.g. 119551
    name: str                       # full scheme name (plan + option included)
    amc: str                        # fund house, e.g. "HDFC Mutual Fund"
    nav: Optional[float]            # latest net asset value (None if not published)
    nav_date: Optional[_date]       # date the NAV applies to
    isin_growth: str = ""           # ISIN (Growth / IDCW-Payout); "" if none
    isin_reinvestment: str = ""     # ISIN (IDCW-Reinvestment); "" if none
    category: str = ""              # AMFI category, e.g. "Large Cap Fund"
    structure: str = ""             # "open", "close" or "interval"
    scheme_type: str = ""           # "equity", "debt", "hybrid", "other", ...


@dataclass(frozen=True)
class AMC:
    """A fund house (Asset Management Company) listed on AMFI."""

    name: str                       # e.g. "SBI Mutual Fund"
    scheme_count: int               # number of schemes currently publishing a NAV
