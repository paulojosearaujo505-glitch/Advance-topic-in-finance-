"""
Circular pairs-block bootstrap for the HAC joint zero-alpha Wald test.

Within each sample/model, center excess returns by subtracting their fitted
OLS intercepts. This sets the intercept vector of the empirical regression
to zero. Resample entire monthly rows (all 25 returns and their factors)
in circular blocks; re-estimate alphas and the full HAC covariance in each
draw. The centered studentized Wald statistic is compared with the original
observed statistic, rather than with an asymptotic chi-square cutoff.

The bootstrap assumes approximate stationarity and weak time dependence
within each window. It is a sensitivity check, not an exact finite-sample test;
results can depend on block length, particularly in short samples.
"""

import argparse
from importlib import import_module

import numpy as np
import pandas as pd

hac = import_module("17_hac_joint_alpha_test")
grs = hac.grs
OUTPUT = grs.PROJECT / "output" / "block_bootstrap_results.csv"
BLOCK_LENGTHS = (12, 24)
DEFAULT_REPLICATIONS = 1999
DEFAULT_SEED = 2026


def circular_block_indices(t, block_length, rng):
    """Draw T indices by concatenating independently selected circular blocks."""
    if not 1 <= block_length < t:
        raise ValueError("Block length must be positive and smaller than the sample.")
    n_blocks = (t + block_length - 1) // block_length
    starts = rng.integers(0, t, size=n_blocks)
    return ((starts[:, None] + np.arange(block_length)) % t).ravel()[:t]


def bootstrap_wald(excess_returns, factor_returns, block_length, replications, rng):
    """Return bootstrap-calibrated p-values for both HAC bandwidths."""
    if replications < 1:
        raise ValueError("At least one bootstrap replication is required.")
    y = np.asarray(excess_returns, dtype=float)
    fac = np.asarray(factor_returns, dtype=float)
    observed_alpha, observed_scores = hac.fit_alpha_scores(y, fac)
    observed = {
        lag: hac.joint_wald(observed_alpha, observed_scores, lag)
        for lag in hac.HAC_LAGS
    }

    # Imposing zero alphas by shifting the dependent variables is equivalent
    # to centering the resampled intercepts on the full-sample estimate.
    null_y = y - observed_alpha
    t = len(y)
    draws = np.empty((replications, len(hac.HAC_LAGS)))
    for b in range(replications):
        indices = circular_block_indices(t, block_length, rng)
        try:
            alpha_star, scores_star = hac.fit_alpha_scores(null_y[indices], fac[indices])
            for j, lag in enumerate(hac.HAC_LAGS):
                draws[b, j] = hac.joint_wald(alpha_star, scores_star, lag)["Wald_chi2"]
        except (ValueError, np.linalg.LinAlgError) as exc:
            # Do not silently discard invalid draws, which could distort inference.
            raise RuntimeError(
                f"Bootstrap draw {b + 1} failed at block length {block_length}."
            ) from exc

    rows = []
    for j, lag in enumerate(hac.HAC_LAGS):
        statistic = observed[lag]["Wald_chi2"]
        exceedances = int(np.count_nonzero(draws[:, j] >= statistic))
        # Plus-one adjustment avoids reporting a simulated p-value of zero.
        pvalue = (exceedances + 1) / (replications + 1)
        rows.append({
            "HAC_lag": lag,
            "Block_months": block_length,
            "Replications": replications,
            "Exceedances": exceedances,
            "Wald_chi2_observed": statistic,
            "Asymptotic_P_value": observed[lag]["P_value"],
            "Bootstrap_P_value": pvalue,
            "Approx_MC_SE": float(np.sqrt(pvalue * (1 - pvalue) / replications)),
            "Bootstrap_95pct_critical": float(np.quantile(draws[:, j], 0.95)),
            "Reject_bootstrap_5pct": pvalue < grs.SIGNIFICANCE,
        })
    return rows


def main(replications=DEFAULT_REPLICATIONS, seed=DEFAULT_SEED):
    if replications < 1 or seed < 0:
        raise ValueError("Use positive replications and a nonnegative seed.")
    portfolios = grs.load_monthly_csv("ff_25_portfolios.csv")
    factors = grs.load_monthly_csv("ff_factors.csv")
    if portfolios.shape[1] != 25 or not portfolios.columns.is_unique:
        raise ValueError("Expected 25 distinct size/book-to-market portfolios.")

    rows = []
    print(f"--- Circular Block Bootstrap: {replications} draws per specification ---", flush=True)
    for sample_idx, (sample, start, end) in enumerate(grs.SAMPLES):
        excess, fac = grs.select_sample(portfolios, factors, start, end)
        for block_length in BLOCK_LENGTHS:
            for model, columns in grs.MODELS.items():
                print(f"Running {sample} | {model} | block={block_length} months...", flush=True)
                # Both models in a given sample and block specification use
                # the same resampled month indices for comparability.
                rng = np.random.default_rng(
                    np.random.SeedSequence([seed, sample_idx, block_length])
                )
                for result in bootstrap_wald(
                    excess, fac[columns], block_length, replications, rng
                ):
                    rows.append({
                        "Sample": sample,
                        "Start": start,
                        "End": end,
                        "Model": model,
                        "T_months": len(excess),
                        "N_portfolios": excess.shape[1],
                        "K_factors": len(columns),
                        "Seed": seed,
                        **result,
                    })

    results = pd.DataFrame(rows)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT, index=False)
    columns = [
        "Sample", "Model", "Block_months", "HAC_lag",
        "Asymptotic_P_value", "Bootstrap_P_value", "Reject_bootstrap_5pct",
    ]
    print("\n--- Joint Zero-Alpha Test: Bootstrap Results ---")
    print(results[columns].to_string(index=False, float_format=lambda v: f"{v:.6g}"))
    print(f"\nSmallest attainable bootstrap p-value: {1/(replications+1):.6g}")
    print("P-values are approximate; check sensitivity to both block lengths and HAC lags.")
    print("No adjustment across models, periods or bandwidth choices.")
    print(f"Results saved to {OUTPUT}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replications", type=int, default=DEFAULT_REPLICATIONS)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()
    main(args.replications, args.seed)
