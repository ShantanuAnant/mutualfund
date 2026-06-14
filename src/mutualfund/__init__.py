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

    nav = mf.get_nav(119018)          # latest NAV for one scheme code
    schemes = mf.search("HDFC Large") # find schemes by name

AMC master profiles (sponsor, trustees, directors, contacts, social media)
come from AMFI's member pages::

    mf.get_amc_members()              # list every fund house + its AMFI id
    profile = mf.get_amc_profile("ICICI Prudential")
    print(profile.sebi_regid, profile.ceo, profile.trustees)

The first NAV call downloads the NAV file (a few MB) and caches it for the rest
of the process. Pass ``refresh=True`` to any function to force a fresh download.
"""
from __future__ import annotations

from typing import List, Optional, Union

from .client import NAV_ALL_URL, AMFIClient
from .members import AMFIMembersClient
from .models import AMC, AMCMember, AMCProfile, MobileApp, Scheme, SocialLink

__all__ = [
    "AMC",
    "AMCMember",
    "AMCProfile",
    "MobileApp",
    "SocialLink",
    "Scheme",
    "AMFIClient",
    "AMFIMembersClient",
    "NAV_ALL_URL",
    "get_amcs",
    "get_schemes",
    "get_scheme",
    "get_nav",
    "search",
    "get_amc_members",
    "get_amc_profile",
]

__version__ = "0.1.0"

# Shared clients back the module-level helpers so each AMFI source is fetched
# and cached once per process. Use your own client instances for isolated state.
_default_client = AMFIClient()
_members_client = AMFIMembersClient()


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


def get_amc_members(refresh: bool = False) -> List[AMCMember]:
    """Return every fund house from AMFI's members page, each with its AMFI id.

    Use the :attr:`~mutualfund.AMCMember.mf_id` to fetch a full profile.
    """
    return _members_client.members(refresh=refresh)


def get_amc_profile(amc: Union[int, str]) -> Optional[AMCProfile]:
    """Return the full :class:`AMCProfile` for a fund house.

    ``amc`` may be an AMFI member id (``20``) or a name substring
    (``"ICICI Prudential"``). Returns ``None`` if no match is found.
    """
    if isinstance(amc, int):
        return _members_client.profile(amc)
    return _members_client.profile_by_name(amc)
