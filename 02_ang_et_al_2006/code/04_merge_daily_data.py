"""Align daily FF3 factors and volatility changes on trading dates.

VXO and VIX remain separate; the original aggregate volatility analysis
uses VXO during 1986–2000. All returns and changes are in decimal units.
The Fama-French market factor is a convenient public-data input; the
original paper uses the CRSP value-weighted market index, so it is not
an exact substitute until we can compare with CRSP.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def load_daily(filename, columns):
    frame = pd.read_csv(DATA / filename, parse_dates=["Date"])
    frame = frame.set_index("Date").sort_index()
    if frame.empty or frame.index.has_duplicates or frame.index.hasnans:
        raise ValueError(f"{filename}: empty data or invalid/duplicate dates")
    return frame[columns].apply(pd.to_numeric, errors="raise")


def align(ff, vol, start, end):
    """Audit unmatched dates before taking the intersection."""
    ff = ff.loc[start:end].copy()
    vol = vol.loc[start:end].copy()
    if ff.empty or vol.empty:
        raise ValueError("Empty source sample.")
    audit = {
        "Factor dates": len(ff),
        "Volatility dates": len(vol),
        "Factor-only dates": len(ff.index.difference(vol.index)),
        "Volatility-only dates": len(vol.index.difference(ff.index)),
    }
    joined = ff.join(vol, how="inner", validate="one_to_one")
    audit["Common dates"] = len(joined)
    audit["Common dates with missing values"] = int(joined.isna().any(axis=1).sum())
    # Initial missing change is expected: no prior downloaded close.
    # Do not fill missing values with zero or forward-fill them.
    valid = joined.dropna()
    if valid.empty:
        raise ValueError("No complete common observations.")
    audit["Complete common dates"] = len(valid)
    audit["Start"] = valid.index.min().strftime("%Y-%m-%d")
    audit["End"] = valid.index.max().strftime("%Y-%m-%d")
    return valid, audit


def main():
    ff = load_daily("ff3_daily.csv", ["Mkt-RF", "SMB", "HML", "RF"])
    vxo = load_daily("vxo_daily_changes.csv", ["Level_decimal", "Delta_decimal"])
    vix = load_daily("vix_daily_changes.csv", ["Level_decimal", "Delta_decimal"])
    samples = [
        ("Original VXO", vxo, "1986-01-01", "2000-12-31", "ff3_vxo_original.csv"),
        ("Full VXO", vxo, "1986-01-01", "2021-09-23", "ff3_vxo_daily.csv"),
        ("Modern VIX", vix, "1990-01-01", "2025-12-31", "ff3_vix_daily.csv"),
    ]
    reports = {}
    for name, vol, start, end, filename in samples:
        merged, audit = align(ff, vol, start, end)
        merged.to_csv(DATA / filename, index_label="Date", date_format="%Y-%m-%d")
        reports[name] = audit
        print(f"Saved: {filename}")
    print("\n--- Trading-date alignment audit ---")
    print(pd.DataFrame(reports).to_string())
    print("\nNo stock-return regressions or predictive lags applied yet.")


if __name__ == "__main__":
    main()
