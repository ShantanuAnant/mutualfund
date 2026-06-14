from datetime import date
from pathlib import Path

import pytest

from mutualfund import AMFIClient, Scheme
from mutualfund.parser import parse_navall

FIXTURE = Path(__file__).parent / "fixtures" / "navall_sample.txt"


@pytest.fixture(scope="module")
def schemes():
    return parse_navall(FIXTURE.read_text(encoding="utf-8"))


def test_parses_all_data_rows(schemes):
    # Six data rows in the fixture; headers/AMC/category lines are not schemes.
    assert len(schemes) == 6
    assert all(isinstance(s, Scheme) for s in schemes)


def test_scheme_fields(schemes):
    hdfc = next(s for s in schemes if s.code == 119551)
    assert hdfc.name == "HDFC Large Cap Fund - Growth Option"
    assert hdfc.amc == "HDFC Mutual Fund"
    assert hdfc.nav == pytest.approx(1100.5)
    assert hdfc.nav_date == date(2025, 5, 19)
    assert hdfc.isin_growth == "INF179K01YV8"
    assert hdfc.isin_reinvestment == ""        # "-" becomes empty string
    assert hdfc.category == "Large Cap Fund"
    assert hdfc.structure == "open"
    assert hdfc.scheme_type == "equity"


def test_amc_changes_within_category(schemes):
    # SBI appears under the same category block, right after HDFC.
    sbi = next(s for s in schemes if s.code == 125497)
    assert sbi.amc == "SBI Mutual Fund"
    assert sbi.scheme_type == "equity"


def test_category_and_type_detection(schemes):
    liquid = next(s for s in schemes if s.code == 100027)
    assert liquid.scheme_type == "debt"
    assert liquid.category == "Liquid Fund"

    index = next(s for s in schemes if s.code == 120716)
    assert index.scheme_type == "index"
    assert index.category == "Index Funds"


def test_missing_nav_is_none(schemes):
    # "N.A." NAV and "-" date both parse to None, not an error.
    blank = next(s for s in schemes if s.code == 120717)
    assert blank.nav is None
    assert blank.nav_date is None


def test_isin_reinvestment_kept(schemes):
    idcw = next(s for s in schemes if s.code == 119552)
    assert idcw.isin_growth == "INF179K01YW6"
    assert idcw.isin_reinvestment == "INF179K01YX4"


# ── Client queries (offline: feed the client a parsed cache directly) ──────────

@pytest.fixture
def client(schemes):
    c = AMFIClient()
    c._schemes = schemes  # bypass the network for a deterministic test
    return c


def test_client_amcs(client):
    amcs = {a.name: a.scheme_count for a in client.amcs()}
    assert amcs["HDFC Mutual Fund"] == 2
    assert amcs["SBI Mutual Fund"] == 2
    assert amcs["UTI Mutual Fund"] == 2
    # Sorted alphabetically.
    assert [a.name for a in client.amcs()] == sorted(amcs)


def test_client_by_amc_is_case_insensitive(client):
    assert len(client.by_amc("hdfc mutual fund")) == 2


def test_client_scheme_and_nav(client):
    assert client.scheme(125497).name.startswith("SBI Bluechip")
    assert client.nav(125497) == pytest.approx(88.7654)
    assert client.scheme(999999) is None
    assert client.nav(999999) is None


def test_client_search(client):
    hits = client.search("nifty 50")
    assert len(hits) == 2
    assert all("Nifty 50" in s.name for s in hits)
