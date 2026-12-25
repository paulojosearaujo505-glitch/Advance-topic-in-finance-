"""Download historical VXO and modern VIX daily closing values from FRED.

Ang et al. (2006), Section I.B.1 and footnote 6, use the original
S&P 100-based volatility index (now VXO) during 1986-2000.
Modern VIX is S&P 500-based and is kept separate for later extensions.

Sources:
    https://fred.stlouisfed.org/series/VXOCLS
    https://fred.stlouisfed.org/series/VIXCLS

The two files contain index levels in percentage points (20 means
20% annualized implied volatility), not daily stock returns.
Missing closes (e.g. holidays) are dropped, not forward-filled.
Raw downloaded data are ignored by Git; do not redistribute them.
"""
from pathlib import Path
from io import BytesIO
from urllib.request import urlopen

import pandas as pd


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
END_DATE = "2025-12-31"


def clean_series(raw, series, start, end):
    """Validate and normalize one daily closing-value series."""
    date_column = next(
        (c for c in ("observation_date", "DATE") if c in raw.columns), None
    )
    if date_column is None or series not in raw:
        raise ValueError(f"Unexpected FRED columns: {list(raw.columns)}")

    data = raw[[date_column, series]].rename(
        columns={date_column: "Date", series: series}
    ).copy()
    data["Date"] = pd.to_datetime(data["Date"], errors="raise")
    data[series] = pd.to_numeric(data[series], errors="raise")
    data = data.loc[data["Date"].between(start, end)].copy()
    missing = int(data[series].isna().sum())
    data = data.dropna(subset=[series]).sort_values("Date")

    if data.empty or data["Date"].duplicated().any():
        raise ValueError(f"{series}: empty data or duplicate dates")
    if not data[series].between(0, float("inf"), inclusive="neither").all():
        raise ValueError(f"{series}: nonpositive or nonfinite levels")
    if data["Date"].iloc[0].year != pd.Timestamp(start).year:
        raise ValueError(f"{series}: missing expected starting year")
    if data["Date"].iloc[-1].year != pd.Timestamp(end).year:
        raise ValueError(f"{series}: missing expected ending year")

    return data, missing


def fetch_series(series, start, end, filename):
    url = (
        f"https://fred.stlouisfed.org/graph/fredgraph.csv"
        f"?id={series}&cosd={start}&coed={end}"
    )
    with urlopen(url, timeout=60) as response:
        raw = pd.read_csv(BytesIO(response.read()), na_values=["."])
    data, missing = clean_series(raw, series, start, end)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    destination = DATA_DIR / filename
    data.to_csv(destination, index=False, date_format="%Y-%m-%d")
    print(f"{series}: {len(data):,} daily closes")
    print(f"Coverage: {data['Date'].min():%Y-%m-%d} to "
          f"{data['Date'].max():%Y-%m-%d}")
    print(f"Missing closes dropped: {missing}")
    print(f"Saved: {destination}\n")
    return data


def main():
    print("--- Historical implied volatility data ---")
    vxo = fetch_series("VXOCLS", "1986-01-02", "2021-09-23",
                       "vxo_daily.csv")
    fetch_series("VIXCLS", "1990-01-02", END_DATE, "vix_daily.csv")
    original = vxo.loc[vxo["Date"].between("1986-01-01", "2000-12-31")]
    print(f"Original-paper VXO sample: {len(original):,} daily closes")
    print(f"Mean level: {original['VXOCLS'].mean():.2f} index points")
    print("Download complete. VIX and VXO have not been spliced.")


if __name__ == "__main__":
    main()
