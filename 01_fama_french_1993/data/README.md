# Fama–French equity datasets

The analysis uses two public datasets from [Kenneth French's Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html):

| Local file | Contents |
|---|---|
| `ff_factors.csv` | Monthly market excess return (Mkt-RF), size (SMB), value (HML), and risk-free return (RF). |
| `ff_25_portfolios.csv` | Monthly value-weighted returns for 25 U.S. portfolios formed on size and book-to-market equity. |

The downloader selects the first monthly data section, converts YYYYMM dates to a monthly date index, converts percentage returns into decimals, and truncates the source series through December 2025. The source series begins in July 1926; the equity regressions begin in July 1963.

## Generate the inputs

From the repository root, after installing the dependencies in [requirements.txt](../requirements.txt):

```bash
python 01_fama_french_1993/code/03_fetch_ff_data.py
```

Alternatively, the [master reproduction pipeline](../code/run_asset_pricing.py) downloads both files automatically when neither is present and otherwise reuses the existing pair. See the [project README](../README.md) for the one-command workflow.

## Data vintage and reproducibility

The input CSVs are excluded from Git. The tracked research outputs were successfully reproduced in a fresh Python environment using the same local inputs. The cutoff fixes the end of the sample, but a new download can still differ if the provider revises historical observations. Retain a matching copy of both inputs for exact reproduction of a particular run, subject to applicable data-use terms.

See the [research memo](../paper/research_memo.md) for the sample definitions, methods, results and limitations.
