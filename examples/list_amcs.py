"""List every fund house (AMC) and how many schemes it currently publishes."""
import mutualfund as mf


def main() -> None:
    amcs = mf.get_amcs()
    print(f"{len(amcs)} AMCs on AMFI\n")
    for amc in amcs:
        print(f"{amc.scheme_count:>5}  {amc.name}")


if __name__ == "__main__":
    main()
