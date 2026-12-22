"""
HAC-robust joint Wald test of zero portfolio alphas.

Uses Newey-West Bartlett weights at 6 and 12 monthly lags. The full
25-by-25 intercept covariance accounts for cross-portfolio dependence,
heteroskedasticity and serial correlation. The Wald reference distribution
is asymptotic chi-square, not the classical finite-sample GRS F distribution.

No finite-sample covariance rescaling is applied, matching the convention
used by the earlier HAC regression scripts. All p-values are unadjusted
across model/sample/lag choices. Reuses the GRS script's data validation and
sample definitions so comparisons use the same balanced monthly panels.
"""

from importlib import import_module

import numpy as np
import pandas as pd
from scipy.stats import chi2

# Number-prefixed script names require importlib rather than import syntax.
grs = import_module("16_grs_test")
OUTPUT = grs.PROJECT / "output" / "hac_joint_alpha_results.csv"
HAC_LAGS = (6, 12)


def fit_alpha_scores(excess_returns, factor_returns):
    """Estimate OLS and obtain each month's contribution to the alpha vector."""
    y = np.asarray(excess_returns, dtype=float)
    fac = np.asarray(factor_returns, dtype=float)
    if y.ndim != 2 or fac.ndim != 2 or len(y) != len(fac):
        raise ValueError("Returns and factors must be aligned 2D arrays.")
    if not np.isfinite(y).all() or not np.isfinite(fac).all():
        raise ValueError("Return and factor observations must be finite.")
    t, n = y.shape
    k = fac.shape[1]
    if n < 1 or k < 1 or t <= n + k:
        raise ValueError("The joint alpha test requires T > N + K.")

    x = np.column_stack([np.ones(t), fac])
    coefs, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank != k + 1:
        raise ValueError("The factor design matrix is rank deficient.")
    residuals = y - x @ coefs

    # The intercept row of (X'X)^(-1) X' gives each month's OLS
    # intercept weight. Applying it to all residuals preserves
    # covariances between every pair of portfolios.
    selector = np.zeros(k + 1)
    selector[0] = 1
    weights = x @ np.linalg.solve(x.T @ x, selector)
    scores = weights[:, None] * residuals
    return coefs[0], scores


def newey_west_covariance(scores, lag):
    """Newey-West covariance of estimated alphas (no extra T scaling)."""
    if not 0 <= lag < len(scores):
        raise ValueError("HAC lag must be between zero and T-1.")
    covariance = scores.T @ scores
    for h in range(1, lag + 1):
        weight = 1 - h / (lag + 1)
        cross = scores[h:].T @ scores[:-h]
        covariance += weight * (cross + cross.T)
    return (covariance + covariance.T) / 2


def joint_wald(alphas, scores, lag):
    covariance = newey_west_covariance(scores, lag)
    n = len(alphas)
    if np.linalg.matrix_rank(covariance) != n:
        raise ValueError(f"Singular alpha covariance at HAC({lag}); Wald test undefined.")
    try:
        # Cholesky verifies positive definiteness and yields a stable
        # quadratic form without computing the covariance inverse.
        lower = np.linalg.cholesky(covariance)
        z = np.linalg.solve(lower, alphas)
    except np.linalg.LinAlgError as exc:
        raise ValueError(f"Alpha covariance not positive definite at HAC({lag}).") from exc
    statistic = float(z @ z)
    pvalue = float(chi2.sf(statistic, n))
    return {
        "HAC_lag": lag,
        "Wald_chi2": statistic,
        "DF": n,
        "P_value": pvalue,
        "Reject_5pct": pvalue < grs.SIGNIFICANCE,
        "Alpha_cov_condition_number": float(np.linalg.cond(covariance)),
    }


def main():
    portfolios = grs.load_monthly_csv("ff_25_portfolios.csv")
    factors = grs.load_monthly_csv("ff_factors.csv")
    if portfolios.shape[1] != 25 or not portfolios.columns.is_unique:
        raise ValueError("Expected 25 distinct size/book-to-market portfolios.")

    rows = []
    for sample, start, end in grs.SAMPLES:
        excess, fac = grs.select_sample(portfolios, factors, start, end)
        for model, columns in grs.MODELS.items():
            alphas, scores = fit_alpha_scores(excess, fac[columns])
            for lag in HAC_LAGS:
                rows.append({
                    "Sample": sample,
                    "Start": start,
                    "End": end,
                    "Model": model,
                    "T_months": len(excess),
                    "N_portfolios": excess.shape[1],
                    "K_factors": len(columns),
                    **joint_wald(alphas, scores, lag),
                })

    results = pd.DataFrame(rows)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT, index=False)
    print("--- HAC-Robust Joint Alpha Wald Test ---")
    display_cols = [
        "Sample", "Model", "T_months", "HAC_lag",
        "Wald_chi2", "DF", "P_value", "Reject_5pct",
    ]
    print(results[display_cols].to_string(index=False, float_format=lambda v: f"{v:.6g}"))
    print("\nNull: all 25 portfolio alphas equal zero.")
    print("Asymptotic chi-square inference; not a finite-sample exact test.")
    print("HAC(6) and HAC(12) are reported separately without multiple-testing adjustment.")
    print("With 25 restrictions, finite-sample distortion is possible.")
    print(f"\nResults saved to {OUTPUT}")


if __name__ == "__main__":
    main()
