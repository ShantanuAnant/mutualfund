"""Download and query AMFI NAV data.

:class:`AMFIClient` fetches ``NAVAll.txt`` once, parses it, and caches the
result so repeated lookups are instant. Most users can ignore this class and
use the module-level helpers in :mod:`mutualfund` instead.
"""
from __future__ import annotations

from typing import List, Optional

import requests

from .models import AMC, Scheme
from .parser import parse_navall

#: Public AMFI endpoint for the daily NAV file (no API key or cookies needed).
NAV_ALL_URL = "https://portal.amfiindia.com/spages/NAVAll.txt"

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)


class AMFIClient:
    """Client for AMFI's daily NAV file.

    Parameters
    ----------
    url:
        Override the NAV file URL (defaults to :data:`NAV_ALL_URL`).
    timeout:
        Per-request timeout in seconds.
    session:
        An existing :class:`requests.Session` to reuse. One is created if
        omitted.
    """

    def __init__(
        self,
        url: str = NAV_ALL_URL,
        timeout: int = 60,
        session: Optional[requests.Session] = None,
    ):
        self.url = url
        self.timeout = timeout
        self.session = session or requests.Session()
        self.session.headers.setdefault("User-Agent", _USER_AGENT)
        self._schemes: Optional[List[Scheme]] = None

    # ── Fetching ──────────────────────────────────────────────────────────────

    def fetch_raw(self) -> str:
        """Download and return the raw ``NAVAll.txt`` text."""
        response = self.session.get(self.url, timeout=self.timeout)
        response.raise_for_status()
        return response.content.decode("utf-8", errors="replace")

    def schemes(self, refresh: bool = False) -> List[Scheme]:
        """Return every scheme with its latest NAV.

        The file is downloaded and parsed on the first call and cached
        afterwards. Pass ``refresh=True`` to fetch a fresh copy.
        """
        if self._schemes is None or refresh:
            self._schemes = parse_navall(self.fetch_raw())
        return self._schemes

    # ── Queries ───────────────────────────────────────────────────────────────

    def amcs(self, refresh: bool = False) -> List[AMC]:
        """Return all fund houses, sorted by name, with their scheme counts."""
        counts: dict = {}
        for scheme in self.schemes(refresh=refresh):
            if scheme.amc:
                counts[scheme.amc] = counts.get(scheme.amc, 0) + 1
        return [AMC(name=name, scheme_count=counts[name]) for name in sorted(counts)]

    def by_amc(self, amc: str, refresh: bool = False) -> List[Scheme]:
        """Return all schemes for one fund house (case-insensitive match)."""
        needle = amc.strip().lower()
        return [s for s in self.schemes(refresh=refresh) if s.amc.lower() == needle]

    def scheme(self, code: int, refresh: bool = False) -> Optional[Scheme]:
        """Return the scheme with the given AMFI code, or ``None``."""
        for s in self.schemes(refresh=refresh):
            if s.code == code:
                return s
        return None

    def nav(self, code: int, refresh: bool = False) -> Optional[float]:
        """Return the latest NAV for one scheme code, or ``None`` if not found."""
        scheme = self.scheme(code, refresh=refresh)
        return scheme.nav if scheme else None

    def search(self, query: str, refresh: bool = False) -> List[Scheme]:
        """Return schemes whose name contains ``query`` (case-insensitive)."""
        needle = query.strip().lower()
        return [s for s in self.schemes(refresh=refresh) if needle in s.name.lower()]
