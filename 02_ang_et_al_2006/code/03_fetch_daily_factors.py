"""Download daily US Fama-French three-factor returns for Ang et al. (2006).

Source: Kenneth French Data Library (current data vintage).
Original IVOL period: July 1963–December 2000.
Extension cutoff: December 2025.
Source values are percent returns; output values are decimal returns.
"""
import csv
import io
import re
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import pandas as pd

URL = ("https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
       "F-F_Research_Data_Factors_daily_CSV.zip")
DATA_DIR = Path(__file__).resolve().parents[1] / "data"
START = "1963-07-01"
END = "2025-12-31"
COLUMNS = ["Mkt-RF", "SMB", "HML", "RF"]


def parse_factors(text):
    """Identify the daily factor header and extract YYYYMMDD observations."""
    rows = list(csv.reader(io.StringIO(text)))
    header = next((i for i, row in enumerate(rows)
                   if [v.strip() for v in row[1:]] == COLUMNS), None)
    if header is None:
        raise ValueError("Daily FF3 header not found.")
    records = []
    for row in rows[header + 1:]:
        if not row or not re.fullmatch(r"\d{8}", row[0].strip()):
            if records:
                break
            continue
        if len(row) != 5:
            raise ValueError(f"Unexpected row: {row}")
        records.append([v.strip() for v in row])
    if not records:
        raise ValueError("No daily factor rows found.")
    data = pd.DataFrame(records, columns=["Date", *COLUMNS])
    data["Date"] = pd.to_datetime(data["Date"], format="%Y%m%d")
    data = data.set_index("Date").sort_index().loc[START:END]
    data = data.astype(float)
    if data.empty or data.index.has_duplicates:
        raise ValueError("Empty sample or duplicate dates.")
    if data.isna().any().any() or data.isin([-99.99, -999, -999.0]).any().any():
        raise ValueError("Missing factor values in sample.")
    if data.index[0].year != 1963 or data.index[-1].year != 2025:
        raise ValueError("Expected sample years are missing.")
    return data / 100


def main():
    with urlopen(URL, timeout=60) as response:
        payload = response.read()
    with ZipFile(io.BytesIO(payload)) as archive:
        member = next(n for n in archive.namelist() if n.lower().endswith(".csv"))
        data = parse_factors(archive.read(member).decode("utf-8-sig"))
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    destination = DATA_DIR / "ff3_daily.csv"
    data.to_csv(destination, date_format="%Y-%m-%d")
    print("--- Daily Fama-French factors (decimal returns) ---")
    print(f"Shape: {data.shape}")
    print(f"Coverage: {data.index.min():%Y-%m-%d} to {data.index.max():%Y-%m-%d}")
    print(data.head().to_string())
    print(f"Saved: {destination}")


if __name__ == "__main__":
    main()
