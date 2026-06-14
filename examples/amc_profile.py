"""Print the full AMFI master profile of a fund house.

Usage::

    python examples/amc_profile.py "ICICI Prudential"
    python examples/amc_profile.py 20
"""
import sys

import mutualfund as mf


def main() -> None:
    arg = sys.argv[1] if len(sys.argv) > 1 else "ICICI Prudential"
    key = int(arg) if arg.isdigit() else arg

    p = mf.get_amc_profile(key)
    if p is None:
        print(f"No AMC found for {arg!r}.")
        return

    print(f"{p.name}  (AMFI id {p.mf_id})")
    print(f"  SEBI reg id : {p.sebi_regid}")
    print(f"  Set up      : {p.setup_date}")
    print(f"  AMC         : {p.amc_name}")
    print(f"  Sponsors    : {p.sponsors}")
    print(f"  CEO         : {p.ceo}")
    print(f"  Compliance  : {p.compliance_officer}")
    print(f"  Trustees    : {', '.join(p.trustees)}")
    print(f"  Directors   : {', '.join(p.directors)}")
    print(f"  Address     : {p.address}")
    print(f"  Phone       : {p.phone}    Email: {p.email}")
    print(f"  Website     : {p.website}")
    print(f"  Auditors    : {p.auditors}")
    print(f"  Custodians  : {', '.join(p.custodians)}")
    print(f"  Registrar   : {p.registrar}")

    if p.mobile_apps:
        print("  Mobile apps :")
        for app in p.mobile_apps:
            print(f"      [{app.platform}] {app.name} -> {app.url}")

    if p.social:
        print("  Social      :")
        for link in p.social:
            print(f"      {link.platform:10s} {link.url}")


if __name__ == "__main__":
    main()
