"""Parser for AMFI's ``NAVAll.txt`` file.

The file is a flat, semicolon-delimited text dump grouped into blocks::

    Scheme Code;ISIN Div Payout/ ISIN Growth;ISIN Div Reinvestment;Scheme Name;Net Asset Value;Date
    Open Ended Schemes(Equity Scheme - Large Cap Fund)      <- category header
    HDFC Mutual Fund                                        <- AMC header (no ';')
    119551;INF179K01YV8;-;HDFC Large Cap Fund - Growth;1100.50;19-May-2025   <- data row
    ...

:func:`parse_navall` turns that text into a list of :class:`~mutualfund.models.Scheme`
objects. It does no network I/O, so it is easy to unit-test against a saved file.
"""
from __future__ import annotations

import re
from datetime import datetime
from datetime import date as _date
from typing import List, Optional

from .models import Scheme

_DATE_FMT = "%d-%b-%Y"  # e.g. 19-May-2025

# Lines that introduce a new scheme category (and therefore a scheme type).
_CATEGORY_RE = re.compile(r"^(Open Ended|Close Ended|Interval)", re.IGNORECASE)

# Maps the leading words of an AMFI category to a coarse scheme type.
_TYPE_PREFIXES = (
    ("Debt Scheme", "debt"),
    ("Equity Scheme", "equity"),
    ("Hybrid Scheme", "hybrid"),
    ("Solution Oriented Scheme", "solution"),
)


def _parse_date(value: str) -> Optional[_date]:
    """Parse ``DD-MMM-YYYY`` into a ``date``; return ``None`` if unparseable."""
    value = (value or "").strip()
    if not value or value in ("-", "N.A.", "NA"):
        return None
    try:
        return datetime.strptime(value, _DATE_FMT).date()
    except ValueError:
        return None


def _parse_float(value: str) -> Optional[float]:
    """Parse a NAV string into a ``float``; return ``None`` if empty / N.A."""
    value = (value or "").strip()
    if not value or value in ("-", "N.A.", "NA"):
        return None
    try:
        return float(value)
    except ValueError:
        return None


def _parse_category(header: str):
    """Split a category header into ``(structure, scheme_type, category)``.

    ``"Open Ended Schemes(Equity Scheme - Large Cap Fund)"``
        -> ``("open", "equity", "Large Cap Fund")``
    """
    text = header.strip()
    low = text.lower()
    if low.startswith("open ended"):
        structure = "open"
    elif low.startswith("close ended"):
        structure = "close"
    else:
        structure = "interval"

    match = re.search(r"\((.+)\)", text)
    inner = re.sub(r"\s+", " ", match.group(1).strip()) if match else text

    for prefix, scheme_type in _TYPE_PREFIXES:
        if inner.startswith(prefix):
            category = inner[len(prefix):].lstrip(" -").strip()
            return structure, scheme_type, category

    if inner.startswith("Other Scheme"):
        category = inner[len("Other Scheme"):].lstrip(" -").strip()
        if "ETF" in category:
            scheme_type = "etf"
        elif "Index" in category:
            scheme_type = "index"
        elif "FoF" in category or "Fund of Fund" in category:
            scheme_type = "fof"
        else:
            scheme_type = "other"
        return structure, scheme_type, category

    return structure, "other", inner


def parse_navall(text: str) -> List[Scheme]:
    """Parse the contents of ``NAVAll.txt`` into a list of :class:`Scheme`.

    Rows that are not valid scheme rows (blank lines, the column header, and
    category headers) are used to set context but never produce a ``Scheme``.
    """
    structure, scheme_type, category = "open", "other", ""
    amc = ""
    schemes: List[Scheme] = []

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("Scheme Code"):
            continue

        if _CATEGORY_RE.match(line):
            structure, scheme_type, category = _parse_category(line)
            continue

        parts = line.split(";")
        if len(parts) >= 6 and parts[0].strip().isdigit():
            # Data row: Code ; ISIN1 ; ISIN2 ; Name ; NAV ; Date
            isin1 = parts[1].strip()
            isin2 = parts[2].strip()
            schemes.append(
                Scheme(
                    code=int(parts[0].strip()),
                    name=parts[3].strip(),
                    amc=amc,
                    nav=_parse_float(parts[4]),
                    nav_date=_parse_date(parts[5]),
                    isin_growth="" if isin1 == "-" else isin1,
                    isin_reinvestment="" if isin2 == "-" else isin2,
                    category=category,
                    structure=structure,
                    scheme_type=scheme_type,
                )
            )
        else:
            # A line with no ';' between category and data rows is an AMC name.
            amc = line

    return schemes
