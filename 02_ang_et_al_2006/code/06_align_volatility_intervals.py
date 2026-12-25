"""Create interval-aligned volatility changes on the FF3 trading calendar.

Do not replace missing volatility closes. Reindex levels to factor dates
before differencing, so a missing close invalidates both adjacent changes.
Extra volatility-only dates are excluded before differencing.
The earlier native-calendar files are retained for comparison.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def read_daily(filename):
    data = pd.read_csv(DATA / filename, parse_dates=["Date"]).set_index("Date").sort_index()
    if data.index.has_duplicates or data.index.hasnans:
        raise ValueError(f"Invalid dates in {filename}")
    return data


def aligned_sample(ff, vol, start, end):
    factors = ff.loc[start:end, ["Mkt-RF", "SMB", "HML", "RF"]].copy()
    levels = vol.reindex(factors.index) / 100
    factors["Level_decimal"] = levels
    factors["Delta_decimal"] = levels.diff()
    result = factors.dropna()
    report = {
        "Factor dates": len(factors),
        "Missing volatility closes": int(levels.isna().sum()),
        "Missing changes": int(factors["Delta_decimal"].isna().sum()),
        "Complete aligned dates": len(result),
    }
    if result.empty:
        raise ValueError("No complete aligned observations.")
    return result, report


def main():
    ff = read_daily("ff3_daily.csv")
    vxo = read_daily("vxo_daily.csv")["VXOCLS"]
    vix = read_daily("vix_daily.csv")["VIXCLS"]
    samples = [
        ("Original VXO", vxo, "1986-01-01", "2000-12-31", "ff3_vxo_original_aligned.csv"),
        ("Full VXO", vxo, "1986-01-01", "2021-09-23", "ff3_vxo_daily_aligned.csv"),
        ("Modern VIX", vix, "1990-01-01", "2025-12-31", "ff3_vix_daily_aligned.csv"),
    ]
    reports = {}
    for label, vol, start, end, filename in samples:
        result, report = aligned_sample(ff, vol, start, end)
        result.to_csv(DATA / filename, index_label="Date", date_format="%Y-%m-%d")
        reports[label] = report
        print(f"Saved: {filename}")
    print("\n--- Factor-calendar alignment ---")
    print(pd.DataFrame(reports).to_string())
    print("\nOriginal native-calendar data retained. No missing closes imputed.")


if __name__ == "__main__":
    main()
