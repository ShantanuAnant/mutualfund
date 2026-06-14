"""Fetch AMC master profiles from AMFI's member pages.

AMFI's ``/aboutamfi?tab=members`` and ``/member/<id>`` pages are server-rendered
Next.js apps that embed their data as ``self.__next_f.push([1, "..."])`` script
blocks (the React Server Components stream). We concatenate those blocks back
into one string and pull the relevant JSON objects out of it.

This is inherently more fragile than the NAV file (it depends on AMFI's page
structure), so it lives in its own module and client.
"""
from __future__ import annotations

import json
import re
from datetime import date as _date
from typing import List, Optional

import requests

from .models import AMCMember, AMCProfile, MobileApp, SocialLink

AMFI_BASE = "https://www.amfiindia.com"

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)

# Platform key -> (name field, url field) in AMFI's detail payload.
_SOCIAL_FIELDS = (
    ("facebook", "fb_name", "fb_pagelink"),
    ("instagram", "instagram_name", "instagram_pagelink"),
    ("youtube", "youtube_name", "youtube_channellink"),
    ("twitter", "x_name", "x_accountlink"),
    ("linkedin", "linkedin_name", "linkedin_url"),
    ("telegram", "telegram_name", "telegram_link"),
    ("whatsapp", "whatsapp_groupname", "whatsapp_link"),
    ("threads", "threads_name", "threads_link"),
)

# Values AMFI uses to mean "nothing here".
_EMPTY = {"", "NA", "N.A.", "NONE", "NULL", "-"}


# ── Value cleaning ────────────────────────────────────────────────────────────

def _clean(value) -> str:
    """Normalise an AMFI value to a stripped string, mapping placeholders to ``""``."""
    if value is None:
        return ""
    text = str(value).strip()
    return "" if text.upper() in _EMPTY else text


def _split(value) -> tuple:
    """Split a comma-separated AMFI list (trustees, directors, custodians)."""
    text = _clean(value)
    return tuple(part.strip() for part in text.split(",") if part.strip())


def _parse_date(value) -> Optional[_date]:
    """Parse AMFI dates: ``DD-MM-YYYY`` or ISO ``YYYY-MM-DD[T...]``."""
    text = _clean(value)
    if not text:
        return None
    if "T" in text:  # ISO timestamp, e.g. "2002-05-27T00:00:00.000Z"
        try:
            return _date.fromisoformat(text[:10])
        except ValueError:
            return None
    parts = text.split("-")
    if len(parts) == 3 and len(parts[0]) == 2:  # DD-MM-YYYY
        try:
            return _date(int(parts[2]), int(parts[1]), int(parts[0]))
        except ValueError:
            return None
    try:
        return _date.fromisoformat(text[:10])  # YYYY-MM-DD fallback
    except ValueError:
        return None


# ── RSC payload extraction ────────────────────────────────────────────────────

def _rsc_payload(html: str) -> str:
    """Concatenate all ``self.__next_f.push([1, "..."])`` string fragments."""
    parts = []
    for raw in re.findall(r'self\.__next_f\.push\(\[1,\s*"((?:[^"\\]|\\.)*)"\]\)', html):
        try:
            parts.append(json.loads(f'"{raw}"'))
        except json.JSONDecodeError:
            parts.append(raw)
    return "".join(parts) if parts else html


def _object_with_key(payload: str, quoted_key: str) -> dict:
    """Return the first JSON object in ``payload`` that contains ``quoted_key``.

    Walks backward from the key to each candidate ``{`` and uses
    :class:`json.JSONDecoder` so nested objects and braces inside string values
    are handled correctly.
    """
    idx = payload.find(quoted_key)
    if idx == -1:
        return {}
    key_name = quoted_key.strip('"')
    decoder = json.JSONDecoder()
    search_end = idx
    while search_end > 0:
        brace = payload.rfind("{", 0, search_end)
        if brace == -1:
            break
        try:
            obj, end = decoder.raw_decode(payload, brace)
            if isinstance(obj, dict) and end > idx and key_name in obj:
                return obj
        except (json.JSONDecodeError, ValueError):
            pass
        search_end = brace
    return {}


def _members_array(payload: str) -> list:
    """Extract the AMC members array (objects keyed by ``mf_id``) from the list page."""
    pos = 0
    while True:
        idx = payload.find('"members":[', pos)
        if idx == -1:
            return []
        start = payload.index("[", idx)
        if '"mf_id"' not in payload[start:start + 80]:
            pos = idx + 1  # a CMS content block, not the AMC array
            continue
        depth = 0
        for i in range(start, len(payload)):
            if payload[i] == "[":
                depth += 1
            elif payload[i] == "]":
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(payload[start:i + 1])
                    except json.JSONDecodeError:
                        return []
        return []


def _detail_dict(payload: str) -> dict:
    """Merge the AMFI detail-page objects (corporate profile + basic info)."""
    merged: dict = {}
    for anchor in ('"ceo_name"', '"sponsor_name"', '"amc_address"',
                   '"SEBI_RegID"', '"emailid_domain"'):
        obj = _object_with_key(payload, anchor)
        if obj:
            merged.update(obj)
    return merged


# ── Builders ──────────────────────────────────────────────────────────────────

def _build_profile(raw: dict) -> AMCProfile:
    """Map a merged AMFI detail dict onto an :class:`AMCProfile`."""
    apps = []
    for platform, name_key, url_key in (
        ("android", "mobileapp_name_android", "mobileapp_link_android"),
        ("ios", "mobileapp_name_ios", "mobileapp_link_ios"),
    ):
        url = _clean(raw.get(url_key))
        if url:
            apps.append(MobileApp(
                platform=platform,
                name=_clean(raw.get(name_key)),
                url=url,
                developer=_clean(raw.get("mobile_appdeveloper_name")),
            ))

    social = []
    for platform, name_key, url_key in _SOCIAL_FIELDS:
        url = _clean(raw.get(url_key))
        if url:
            social.append(SocialLink(platform=platform, name=_clean(raw.get(name_key)), url=url))
    for n in range(1, 4):  # "other media" slots
        url = _clean(raw.get(f"other_media_{n}_link"))
        if url:
            social.append(SocialLink(
                platform=_clean(raw.get(f"other_media_{n}_name")).lower() or "other",
                name=_clean(raw.get(f"other_media_{n}_account")),
                url=url,
            ))

    return AMCProfile(
        mf_id=int(raw.get("mf_id") or raw.get("MF_ID") or 0),
        name=_clean(raw.get("mf_name")),
        amc_name=_clean(raw.get("amc_name")),
        sebi_regid=_clean(raw.get("SEBI_RegID")),
        setup_date=_parse_date(raw.get("amc_setup_date") or raw.get("SetUpDate")),
        incorporation_date=_parse_date(raw.get("amc_incorporation_date")),
        sponsors=_clean(raw.get("sponsor_name")),
        trustee_company=_clean(raw.get("mf_trustee_company")),
        trustees=_split(raw.get("mf_trustee")),
        directors=_split(raw.get("director_name")),
        chairman=_clean(raw.get("chairman_name")),
        ceo=_clean(raw.get("ceo_name")),
        managing_director=_clean(raw.get("md_name")),
        cio_equity=_clean(raw.get("chief_investment_officer_equity")),
        compliance_officer=_clean(raw.get("compliance_off_name")),
        investor_service_officer=_clean(raw.get("investor_service_off_name")),
        address=_clean(raw.get("amc_address")),
        phone=_clean(raw.get("amc_telno")),
        fax=_clean(raw.get("amc_fax")),
        email=_clean(raw.get("amc_email")),
        email_domain=_clean(raw.get("emailid_domain")),
        website=_clean(raw.get("amc_website") or raw.get("website_url")),
        auditors=_clean(raw.get("auditors_name")),
        custodians=_split(raw.get("custodian_name")),
        registrar=_clean(raw.get("registrar_name")),
        mobile_apps=tuple(apps),
        social=tuple(social),
    )


# ── Client ────────────────────────────────────────────────────────────────────

class AMFIMembersClient:
    """Client for AMFI's AMC member list and profile detail pages."""

    def __init__(self, timeout: int = 30, session: Optional[requests.Session] = None):
        self.timeout = timeout
        self.session = session or requests.Session()
        self.session.headers.setdefault("User-Agent", _USER_AGENT)
        self._members: Optional[List[AMCMember]] = None

    def _get_payload(self, path: str) -> str:
        response = self.session.get(f"{AMFI_BASE}{path}", timeout=self.timeout)
        response.raise_for_status()
        return _rsc_payload(response.text)

    def members(self, refresh: bool = False) -> List[AMCMember]:
        """Return all fund houses (one request), sorted by name."""
        if self._members is None or refresh:
            payload = self._get_payload("/aboutamfi?tab=members")
            members = []
            for raw in _members_array(payload):
                mf_id = int(raw.get("mf_id") or 0)
                if not mf_id:
                    continue
                members.append(AMCMember(
                    mf_id=mf_id,
                    name=_clean(raw.get("mf_name")),
                    amc_name=_clean(raw.get("amc_name")),
                    website=_clean(raw.get("amc_website")),
                ))
            self._members = sorted(members, key=lambda m: m.name)
        return self._members

    def profile(self, mf_id: int) -> Optional[AMCProfile]:
        """Return the full :class:`AMCProfile` for an AMFI member id."""
        payload = self._get_payload(f"/member/{mf_id}")
        raw = _detail_dict(payload)
        if not raw:
            return None
        if not raw.get("mf_id"):
            raw["mf_id"] = mf_id
        return _build_profile(raw)

    def find(self, name: str, refresh: bool = False) -> Optional[AMCMember]:
        """Find a member by (case-insensitive) name substring."""
        needle = name.strip().lower()
        for member in self.members(refresh=refresh):
            if needle in member.name.lower():
                return member
        return None

    def profile_by_name(self, name: str) -> Optional[AMCProfile]:
        """Resolve a fund-house name to its id, then fetch the full profile."""
        member = self.find(name)
        return self.profile(member.mf_id) if member else None
