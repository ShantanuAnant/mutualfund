"""mutualfund -- a tiny, dependency-light client for Indian mutual-fund NAVs.

It reads AMFI's public daily ``NAVAll.txt`` file and exposes the two things
people ask for most: the list of fund houses (AMCs) and each scheme's latest
NAV. No API key, no login, no cookies.

Quick start
-----------
::

    import mutualfund as mf

    for amc in mf.get_amcs():
        print(amc.name, amc.scheme_count)

    nav = mf.get_nav(119551)          # latest NAV for one scheme code
    schemes = mf.search("HDFC Large") # find schemes by name

The first call downloads the NAV file (a few MB) and caches it for the rest of
the process. Pass ``refresh=True`` to any function to force a fresh download.
"""
from __future__ import annotations

from typing import List, Optional

from .client import NAV_ALL_URL, AMFIClient
from .models import AMC, Scheme

__all__ = [
    "AMC",
    "Scheme",
    "AMFIClient",
    "NAV_ALL_URL",
    "get_amcs",
    "get_schemes",
    "get_scheme",
    "get_nav",
    "search",
]

__version__ = "0.1.0"

# A shared client backs the module-level helpers so the NAV file is downloaded
# and cached once per process. Use your own AMFIClient() for isolated state.
_default_client = AMFIClient()


def get_amcs(refresh: bool = False) -> List[AMC]:
    """Return all fund houses (AMCs), sorted by name, with scheme counts."""
    return _default_client.amcs(refresh=refresh)


def get_schemes(amc: Optional[str] = None, refresh: bool = False) -> List[Scheme]:
    """Return all schemes with their latest NAV.

    Pass ``amc`` to restrict the result to a single fund house (e.g.
    ``get_schemes("SBI Mutual Fund")``).
    """
    if amc is not None:
        return _default_client.by_amc(amc, refresh=refresh)
    return _default_client.schemes(refresh=refresh)


def get_scheme(code: int, refresh: bool = False) -> Optional[Scheme]:
    """Return the :class:`Scheme` for an AMFI scheme code, or ``None``."""
    return _default_client.scheme(code, refresh=refresh)


def get_nav(code: int, refresh: bool = False) -> Optional[float]:
    """Return the latest NAV for an AMFI scheme code, or ``None``."""
    return _default_client.nav(code, refresh=refresh)


def search(query: str, refresh: bool = False) -> List[Scheme]:
    """Return schemes whose name contains ``query`` (case-insensitive)."""
    return _default_client.search(query, refresh=refresh)
