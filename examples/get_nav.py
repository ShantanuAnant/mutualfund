"""Look up the latest NAV for schemes matching a search term.

Usage::

    python examples/get_nav.py "HDFC Large Cap"
"""
import sys

import mutualfund as mf


def main() -> None:
    query = sys.argv[1] if len(sys.argv) > 1 else "Nifty 50 Index"

    matches = mf.search(query)
    if not matches:
        print(f"No schemes found for {query!r}.")
        return

    print(f"{len(matches)} scheme(s) matching {query!r}:\n")
    for s in matches:
        nav = f"{s.nav:,.4f}" if s.nav is not None else "n/a"
        print(f"[{s.code}] {s.name}")
        print(f"    {s.amc} | NAV {nav} as of {s.nav_date}\n")


if __name__ == "__main__":
    main()
