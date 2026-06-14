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


@dataclass(frozen=True)
class AMCMember:
    """A fund house as listed on AMFI's members page (lightweight).

    Use :attr:`mf_id` to fetch the full :class:`AMCProfile`.
    """

    mf_id: int                      # AMFI member id, e.g. 20
    name: str                       # mutual fund name, e.g. "ICICI Prudential Mutual Fund"
    amc_name: str = ""              # legal AMC name
    website: str = ""               # AMC website


@dataclass(frozen=True)
class MobileApp:
    """An AMC's investor mobile app."""

    platform: str                   # "android" or "ios"
    name: str
    url: str
    developer: str = ""


@dataclass(frozen=True)
class SocialLink:
    """One social-media / messaging presence of an AMC."""

    platform: str                   # "facebook", "instagram", "youtube", "twitter", ...
    name: str                       # display/handle name
    url: str


@dataclass(frozen=True)
class AMCProfile:
    """Full master profile of a fund house from AMFI's member detail page.

    Covers corporate structure, key personnel, contact details, service
    providers, mobile apps and social media. All text fields default to ``""``
    and list fields to ``()`` when AMFI does not publish them.
    """

    mf_id: int
    name: str                       # mutual fund name
    amc_name: str = ""              # legal AMC name
    sebi_regid: str = ""            # SEBI registration id, e.g. "MF/003/93/6"
    setup_date: Optional[_date] = None        # date the mutual fund was set up
    incorporation_date: Optional[_date] = None  # date the AMC was incorporated

    # Corporate structure
    sponsors: str = ""              # sponsor(s), as published
    trustee_company: str = ""
    trustees: tuple = ()            # tuple[str] of trustee names
    directors: tuple = ()           # tuple[str] of AMC director names

    # Key personnel
    chairman: str = ""
    ceo: str = ""
    managing_director: str = ""
    cio_equity: str = ""            # chief investment officer (equity)
    compliance_officer: str = ""
    investor_service_officer: str = ""

    # Contact
    address: str = ""
    phone: str = ""
    fax: str = ""
    email: str = ""
    email_domain: str = ""
    website: str = ""

    # Service providers
    auditors: str = ""
    custodians: tuple = ()          # tuple[str]
    registrar: str = ""             # registrar & transfer agent

    # Digital presence
    mobile_apps: tuple = ()         # tuple[MobileApp]
    social: tuple = ()              # tuple[SocialLink]
