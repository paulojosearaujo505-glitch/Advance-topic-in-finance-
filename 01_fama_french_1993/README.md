# Fama–French (1993): Equity replication and extension

This project compares CAPM and FF3 using 25 U.S. size/book-to-market portfolios from July 1963 to December 2025. The [research memo](paper/research_memo.md) explains the results, assumptions and limitations. The analysis includes HAC inference, Holm correction, structural-break tests, GRS, joint HAC Wald tests and circular block bootstrap calibration.

## Reproduce the analysis

From the repository root, create a Python 3.14.2 environment (the tested interpreter) and install the pinned direct dependencies:

```bash
python -m venv ../ff3-venv
source ../ff3-venv/bin/activate
python -m pip install -r 01_fama_french_1993/requirements.txt
```

On Windows, activate with `..\ff3-venv\Scripts\activate` from Command Prompt or use the corresponding PowerShell activation command.

Then run the complete equity workflow in one command:

```bash
python 01_fama_french_1993/code/run_asset_pricing.py
```

The pipeline downloads the two French Data Library input CSVs if both are missing. If both already exist, it reuses them. It runs the nine analysis scripts in order and stops on the first failure. If exactly one input is missing, it stops instead of mixing potentially different data vintages. The final bootstrap step performs 1,999 draws per specification, so this step may take longer.

To deliberately refresh **both** input files from the live data source, use:

```bash
python 01_fama_french_1993/code/run_asset_pricing.py --download
```

The data downloader caps the sample at December 2025. Historical observations may nevertheless differ from the published memo when the provider revises data; the raw CSVs are excluded from Git. Re-running the workflow overwrites the generated analysis outputs in the `output/` directory. This workflow requires **no FRED API key**.

## Output files

- `table_2_capm_results.csv`, `table_2_ff3_results.csv`, `table_2_ff3_extended_results.csv`: portfolio regression results.
- `subperiod_*.csv`, `subperiod_comparison.png`: FF3 subperiod analysis.
- `structural_break_results.csv`: post-1991 intercept and loading stability.
- `multiple_testing_results.csv`, `multiple_testing_summary.csv`: Holm adjustment.
- `grs_test_results.csv`: classical joint test of zero alphas.
- `hac_joint_alpha_results.csv`: HAC-robust joint Wald inference.
- `block_bootstrap_results.csv`: bootstrap-calibrated joint inference.

All paths above are relative to `01_fama_french_1993/output/`. See the research memo for interpretation and the individual-script commands. The tracked outputs reflect the verified Codespaces run, not a permanently frozen raw-data vintage.

## Separate macroeconomic exercise (optional)

The existing `code/run_full_pipeline.py` is a separate FRED macroeconomic exercise, not the equity reproduction pipeline. It requires the additional `fredapi` package and a `FRED_API_KEY` environment variable. It is not needed to reproduce the asset-pricing results.
