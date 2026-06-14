"""Offline tests for AMC-profile parsing (no network)."""
from datetime import date

from mutualfund import AMCProfile, MobileApp, SocialLink
from mutualfund.members import (
    _build_profile,
    _clean,
    _detail_dict,
    _object_with_key,
    _parse_date,
    _rsc_payload,
    _split,
)

# A representative slice of AMFI's merged detail dict (real ICICI Pru values).
RAW = {
    "mf_id": 20,
    "mf_name": "ICICI Prudential Mutual Fund",
    "amc_name": "ICICI Prudential Asset Management Company Limited",
    "SEBI_RegID": "MF/003/93/6",
    "amc_setup_date": "12-10-1993",
    "amc_incorporation_date": "22-06-1993",
    "sponsor_name": "ICICI Bank Limited and Prudential Plc",
    "mf_trustee_company": "ICICI Prudential Trust Limited",
    "mf_trustee": "Mr. Nilanjan Sinha, Mr. Jyotin Mehta",
    "director_name": "Mr. Nimesh Shah, Mr. S Naren, Mr. Sandeep Batra",
    "ceo_name": "Mr. Nimesh Shah",
    "chief_investment_officer_equity": "Mr. S Naren",
    "compliance_off_name": "Mr. Rakesh Shetty",
    "investor_service_off_name": "Mr. Rajen Kotak",
    "chairman_name": None,
    "amc_address": "ICICI Prudential Mutual Fund Tower, Mumbai",
    "amc_telno": "022 6647 0200",
    "amc_fax": "022 6666 6582",
    "amc_email": "enquiry@icicipruamc.com",
    "emailid_domain": "icicipruamc.com",
    "amc_website": "https://www.icicipruamc.com",
    "auditors_name": "M/s S. R. Batliboi & Co. LLP",
    "custodian_name": "HDFC Bank Limited, Deutsche Bank AG, Citibank N.A.",
    "registrar_name": "Computer Age Management Services Limited",
    "mobileapp_name_android": "i-Invest iPru",
    "mobileapp_link_android": "https://play.google.com/store/apps/details?id=com.iPruAMC",
    "mobileapp_name_ios": "i-Invest iPru",
    "mobileapp_link_ios": "https://apps.apple.com/in/app/i-invest-ipru/id862996339",
    "mobile_appdeveloper_name": "ICICI PRUDENTIAL ASSET MANAGEMENT COMPANY LIMITED",
    "fb_name": "ICICI Prudential Mutual Fund",
    "fb_pagelink": "https://www.facebook.com/iciciprumf",
    "telegram_name": "NA",
    "telegram_link": "NA",
    "other_media_1_name": "YouTube",
    "other_media_1_account": "ICICI ETF",
    "other_media_1_link": "https://www.youtube.com/@ICICIETF",
}


# ── Helpers ───────────────────────────────────────────────────────────────────

def test_clean_maps_placeholders_to_empty():
    assert _clean("NA") == ""
    assert _clean("N.A.") == ""
    assert _clean(None) == ""
    assert _clean("  HDFC  ") == "HDFC"


def test_split_comma_list():
    assert _split("A, B, C") == ("A", "B", "C")
    assert _split("NA") == ()
    assert _split(None) == ()


def test_parse_date_formats():
    assert _parse_date("12-10-1993") == date(1993, 10, 12)        # DD-MM-YYYY
    assert _parse_date("2002-05-27T00:00:00.000Z") == date(2002, 5, 27)  # ISO
    assert _parse_date("NA") is None
    assert _parse_date("garbage") is None


# ── Profile builder ───────────────────────────────────────────────────────────

def test_build_profile_scalar_fields():
    p = _build_profile(RAW)
    assert isinstance(p, AMCProfile)
    assert p.mf_id == 20
    assert p.sebi_regid == "MF/003/93/6"
    assert p.setup_date == date(1993, 10, 12)
    assert p.incorporation_date == date(1993, 6, 22)
    assert p.ceo == "Mr. Nimesh Shah"
    assert p.cio_equity == "Mr. S Naren"
    assert p.email_domain == "icicipruamc.com"
    assert p.chairman == ""           # None -> ""


def test_build_profile_lists():
    p = _build_profile(RAW)
    assert p.trustees == ("Mr. Nilanjan Sinha", "Mr. Jyotin Mehta")
    assert len(p.directors) == 3
    assert p.custodians == ("HDFC Bank Limited", "Deutsche Bank AG", "Citibank N.A.")


def test_build_profile_mobile_apps():
    apps = _build_profile(RAW).mobile_apps
    assert all(isinstance(a, MobileApp) for a in apps)
    assert {a.platform for a in apps} == {"android", "ios"}
    assert apps[0].developer.startswith("ICICI PRUDENTIAL")


def test_build_profile_social_skips_NA_and_keeps_other_media():
    social = _build_profile(RAW).social
    assert all(isinstance(s, SocialLink) for s in social)
    platforms = [s.platform for s in social]
    assert "facebook" in platforms
    assert "telegram" not in platforms          # NA dropped
    # "other media" YouTube (ICICI ETF) is included.
    assert any(s.url.endswith("@ICICIETF") for s in social)


# ── RSC payload extraction ────────────────────────────────────────────────────

def test_rsc_payload_concatenates_fragments():
    html = (
        '<script>self.__next_f.push([1,"hello "])</script>'
        '<script>self.__next_f.push([1,"world"])</script>'
    )
    assert _rsc_payload(html) == "hello world"


def test_object_with_key_handles_nested_objects():
    payload = '...,{"a":1,"icon":{"url":"/x"},"ceo_name":"Mr. Y"},...'
    obj = _object_with_key(payload, '"ceo_name"')
    assert obj["ceo_name"] == "Mr. Y"
    assert obj["icon"] == {"url": "/x"}


def test_detail_dict_merges_two_objects():
    # Corporate object + a separate basic-info object carrying SEBI_RegID.
    payload = (
        '[{"mf_id":20,"ceo_name":"Mr. Y","amc_address":"Mumbai"},'
        '{"MF_ID":"20","SEBI_RegID":"MF/003/93/6","emailid_domain":"x.com"}]'
    )
    merged = _detail_dict(payload)
    assert merged["ceo_name"] == "Mr. Y"
    assert merged["SEBI_RegID"] == "MF/003/93/6"
    assert merged["emailid_domain"] == "x.com"
