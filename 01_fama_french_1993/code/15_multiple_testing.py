"""
Holm-Bonferroni correction for the Fama-French replication and extension.

For each model/sample, hypothesis and HAC bandwidth, adjust across the 25
portfolios at a 5% family-wise error rate. The original-sample FF3 regression
is also the first subperiod, so it is represented only once. HAC(6) and HAC(12)
are reported separately; this does not control the error rate across models,
samples, hypothesis types or bandwidths combined.

Run the regression and structural-break scripts before running this script.
The original CSV files are not modified.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests


OUTPUT_DIR = Path(__file__).resolve().parents[1] / "output"
SIGNIFICANCE = 0.05
N_PORTFOLIOS = 25
HAC_LAGS = (6, 12)

ALPHA_FILES = [
    ("CAPM | 1963-1991", "table_2_capm_results.csv"),
    ("FF3 | 1963-1991 (original subperiod)", "table_2_ff3_results.csv"),
    ("FF3 | 1992-2025", "table_2_ff3_extended_results.csv"),
    ("FF3 | 1992-2007", "subperiod_Post-Pub_1992-2007.csv"),
    ("FF3 | 2008-2025", "subperiod_Modern_2008-2025.csv"),
]


def read_results(filename):
    path = OUTPUT_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(
            f"Missing {path}. Run the corresponding regression script first."
        )
    results = pd.read_csv(path, index_col="Portfolio")
    if (
        len(results) != N_PORTFOLIOS
        or not results.index.is_unique
        or results.index.hasnans
    ):
        raise ValueError(f"{filename} must contain 25 distinct portfolios.")
    return results


def get_pvalues(results, column):
    if column not in results:
        raise ValueError(
            f"Missing {column}. Regenerate the CSV with the updated regression script."
        )
    pvalues = pd.to_numeric(results[column], errors="raise").to_numpy()
    if not np.isfinite(pvalues).all() or ((pvalues < 0) | (pvalues > 1)).any():
        raise ValueError(f"{column} contains invalid p-values.")
    return pvalues


def adjust_family(results, column, sample, hypothesis, lag):
    pvalues = get_pvalues(results, column)
    reject_holm, adjusted, _, _ = multipletests(
        pvalues, alpha=SIGNIFICANCE, method="holm"
    )
    return pd.DataFrame({
        "Sample": sample,
        "Hypothesis": hypothesis,
        "HAC_lag": lag,
        "Portfolio": results.index.to_numpy(),
        "P_value": pvalues,
        "P_value_Holm": adjusted,
        "Reject_Unadjusted": pvalues <= SIGNIFICANCE,
        "Reject_Holm": reject_holm,
    })


def main():
    alpha_results = [(sample, read_results(filename)) for sample, filename in ALPHA_FILES]
    original = alpha_results[1][1]
    original_subperiod = read_results("subperiod_Original_1963-1991.csv")
    structural = read_results("structural_break_results.csv")

    # The original FF3 and original-subperiod runs estimate the same model.
    # Check portfolio identities throughout and confirm the duplicate results.
    expected = set(original.index)
    for label, frame in alpha_results + [
        ("Original FF3 subperiod", original_subperiod),
        ("Structural breaks", structural),
    ]:
        if set(frame.index) != expected:
            raise ValueError(f"Portfolio identities differ in {label}.")

    aligned_subperiod = original_subperiod.reindex(original.index)
    for lag in HAC_LAGS:
        column = f"Alpha_HAC{lag}_pvalue"
        if not np.allclose(
            get_pvalues(original, column),
            get_pvalues(aligned_subperiod, column),
            rtol=1e-9,
            atol=1e-12,
        ):
            raise ValueError(
                "Original FF3 and original subperiod p-values differ. "
                "Rerun scripts 07 and 13 using the same data."
            )

    families = []
    for sample, results in alpha_results:
        for lag in HAC_LAGS:
            families.append(adjust_family(
                results, f"Alpha_HAC{lag}_pvalue", sample, "Alpha = 0", lag
            ))

    for lag in HAC_LAGS:
        sample = "FF3 | 1992 structural break"
        families.append(adjust_family(
            structural, f"Joint_Loadings_pvalue_HAC{lag}",
            sample, "All loading shifts = 0", lag
        ))
        families.append(adjust_family(
            structural, f"Alpha_Shift_HAC{lag}_pvalue",
            sample, "Alpha shift = 0", lag
        ))

    detailed = pd.concat(families, ignore_index=True)
    summary = (
        detailed.groupby(["Sample", "Hypothesis", "HAC_lag"], sort=False)
        .agg(
            N_tests=("Portfolio", "size"),
            Unadjusted_rejections=("Reject_Unadjusted", "sum"),
            Holm_rejections=("Reject_Holm", "sum"),
        )
        .reset_index()
    )

    detailed_path = OUTPUT_DIR / "multiple_testing_results.csv"
    summary_path = OUTPUT_DIR / "multiple_testing_summary.csv"
    detailed.to_csv(detailed_path, index=False)
    summary.to_csv(summary_path, index=False)

    print("--- Holm-Bonferroni Multiple Testing (5% family-wise level) ---")
    print(summary.to_string(index=False))
    print("\nEach row is a separate family of 25 HAC-based tests.")
    print("The original FF3 subperiod is counted only once.")
    print(f"\nDetailed results saved to {detailed_path}")
    print(f"Summary saved to {summary_path}")


if __name__ == "__main__":
    main()
