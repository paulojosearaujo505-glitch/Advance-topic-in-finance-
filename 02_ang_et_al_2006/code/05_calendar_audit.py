"""Audit trading-calendar differences before volatility regressions."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def load_dates(filename):
    dates = pd.DatetimeIndex(pd.read_csv(DATA / filename, usecols=["Date"],
                                         parse_dates=["Date"])["Date"]).sort_values()
    if dates.has_duplicates or dates.hasnans:
        raise ValueError(f"Invalid trading calendar: {filename}")
    return dates


def audit(ff, vol, start, end):
    # Prior observation is calculated on each native calendar before slicing.
    left = pd.Series(ff, index=ff).shift(1).rename("Previous_factor_date")
    right = pd.Series(vol, index=vol).shift(1).rename("Previous_vol_date")
    left = left.loc[start:end]
    right = right.loc[start:end]
    pairs = pd.concat([left, right], axis=1, join="inner")
    known = pairs.notna().all(axis=1)
    mismatch = pairs.loc[known & pairs.iloc[:, 0].ne(pairs.iloc[:, 1])]
    return left.index.difference(right.index), right.index.difference(left.index), mismatch


def main():
    ff = load_dates("ff3_daily.csv")
    samples = [
        ("Original VXO", "vxo_daily.csv", "1986-01-01", "2000-12-31"),
        ("Modern VIX", "vix_daily.csv", "1990-01-01", "2025-12-31"),
    ]
    for label, filename, start, end in samples:
        vol = load_dates(filename)
        factor_only, vol_only, mismatch = audit(ff, vol, start, end)
        print(f"\n--- {label} ---")
        print("Factor-only dates:",
              ", ".join(factor_only.strftime("%Y-%m-%d")) or "None")
        print("Volatility-only dates:",
              ", ".join(vol_only.strftime("%Y-%m-%d")) or "None")
        print(f"Common dates with different previous observation dates: {len(mismatch)}")
        if not mismatch.empty:
            print(mismatch.to_string())
    print("\nAudit only: no source or merged datasets modified.")


if __name__ == "__main__":
    main()
