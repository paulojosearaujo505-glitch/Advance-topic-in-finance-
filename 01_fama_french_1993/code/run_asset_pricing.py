"""
Reproduce the equity asset-pricing workflow documented in the research memo.

Uses existing factor and portfolio CSVs by default. Downloads both if
neither exists, or refreshes them explicitly with --download. A fresh
download can differ from previously published results because French's
historical data may be revised. No FRED API key is required.
"""

import argparse
import os
from pathlib import Path
import subprocess
import sys

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parent
CODE_DIR = PROJECT / "code"
DATA_FILES = (
    PROJECT / "data" / "ff_factors.csv",
    PROJECT / "data" / "ff_25_portfolios.csv",
)
DOWNLOAD_SCRIPT = "03_fetch_ff_data.py"
ANALYSIS_SCRIPTS = (
    "06_capm_regressions.py",
    "07_ff3_regressions.py",
    "09_ff3_extension.py",
    "11_structural_break_test.py",
    "13_subperiod_analysis.py",
    "15_multiple_testing.py",
    "16_grs_test.py",
    "17_hac_joint_alpha_test.py",
    "18_block_bootstrap.py",
)


def main(download=False):
    present = [path.is_file() for path in DATA_FILES]
    if not download and any(present) and not all(present):
        raise RuntimeError(
            "Only one input CSV exists. Restore the matching second file "
            "or run with --download to refresh both."
        )
    fetch = download or not any(present)
    scripts = ((DOWNLOAD_SCRIPT,) if fetch else ()) + ANALYSIS_SCRIPTS

    # Validate the complete execution plan before starting any step.
    for script in scripts:
        if not (CODE_DIR / script).is_file():
            raise FileNotFoundError(f"Missing pipeline step: {script}")

    print(f"Python: {sys.version.split()[0]} ({sys.executable})", flush=True)
    if fetch:
        print("Downloading both input datasets; historical values may be revised.", flush=True)
    else:
        print("Using existing input CSVs (no data refresh).", flush=True)

    env = os.environ.copy()
    env.setdefault("MPLBACKEND", "Agg")

    for index, script in enumerate(scripts, start=1):
        print(f"\n[{index}/{len(scripts)}] {script}", flush=True)
        # Use the same interpreter and repository-root working directory
        # as the master process, preserving child output and stopping on error.
        subprocess.run(
            [sys.executable, str(CODE_DIR / script)],
            cwd=ROOT,
            env=env,
            check=True,
        )
        if script == DOWNLOAD_SCRIPT and not all(p.is_file() for p in DATA_FILES):
            raise RuntimeError("Download step did not produce both input CSV files.")

    print("\nAsset-pricing pipeline completed successfully.", flush=True)
    print(f"Generated results: {PROJECT / 'output'}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--download", action="store_true",
        help="Refresh both input CSVs from the live French Data Library.",
    )
    args = parser.parse_args()
    try:
        main(download=args.download)
    except (RuntimeError, OSError, subprocess.CalledProcessError) as exc:
        print(f"Pipeline stopped: {exc}", file=sys.stderr, flush=True)
        sys.exit(1)
