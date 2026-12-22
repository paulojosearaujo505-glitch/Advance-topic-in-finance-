"""
Gibbons-Ross-Shanken (1989) joint test of zero portfolio alphas.

Classical GRS F-test, not HAC-robust. Its exact reference distribution
requires the classical assumptions (including iid multivariate-normal
regression errors with constant covariance, conditional on the factors).

For covariance normalization, see Kamstra and Shi (2021), "A Note on
the GRS Test", Theorem 1, equation (7):
https://economics.ucr.edu/repec/ucr/wpaper/202111.pdf

Run after 03_fetch_ff_data.py. No existing results are overwritten.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import f

PROJECT = Path(__file__).resolve().parents[1]
DATA = PROJECT / "data"
OUTPUT = PROJECT / "output" / "grs_test_results.csv"
SIGNIFICANCE = 0.05

SAMPLES = [
    ("Original", "1963-07", "1991-12"),
    ("Extended", "1992-01", "2025-12"),
    ("Early extension", "1992-01", "2007-12"),
    ("Modern", "2008-01", "2025-12"),
]
MODELS = {"CAPM": ["Mkt-RF"], "FF3": ["Mkt-RF", "SMB", "HML"]}


def load_monthly_csv(filename):
    frame = pd.read_csv(DATA / filename, index_col="Date", parse_dates=True)
    frame.index = frame.index.to_period("M")
    if frame.index.hasnans or not frame.index.is_unique:
        raise ValueError(f"Invalid or duplicate monthly dates in {filename}.")
    return frame.sort_index().apply(pd.to_numeric, errors="raise")


def select_sample(portfolios, factors, start, end):
    # Require every month and all assets, rather than silently changing
    # the sample. Both models therefore use precisely the same months.
    months = pd.period_range(start, end, freq="M")
    p = portfolios.reindex(months)
    fac = factors.reindex(months)[["Mkt-RF", "SMB", "HML", "RF"]]
    for name, frame in [("portfolios", p), ("factors", fac)]:
        values = frame.to_numpy(dtype=float)
        if not np.isfinite(values).all():
            raise ValueError(f"Missing or nonfinite {name} in {start} to {end}.")
        # The French data library uses -99.99 and -999 as missing codes
        # in percentage units; the downloader converts them to decimals.
        if (
            np.isclose(values, -0.9999, rtol=0, atol=1e-12)
            | np.isclose(values, -9.99, rtol=0, atol=1e-12)
        ).any():
            raise ValueError(f"Missing-value sentinel in {name}: {start} to {end}.")
    return p.sub(fac["RF"], axis=0), fac


def grs_test(excess_returns, factor_returns):
    """Compute the classical GRS statistic for an aligned balanced panel."""
    y = np.asarray(excess_returns, dtype=float)
    factors = np.asarray(factor_returns, dtype=float)
    if y.ndim != 2 or factors.ndim != 2 or len(y) != len(factors):
        raise ValueError("Returns and factors must be aligned 2D arrays.")
    if not np.isfinite(y).all() or not np.isfinite(factors).all():
        raise ValueError("The GRS test requires finite observations.")
    t, n = y.shape
    k = factors.shape[1]
    if n < 1 or k < 1 or t <= n + k:
        raise ValueError("The GRS test requires T > N + K.")

    x = np.column_stack([np.ones(t), factors])
    coefficients, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank != k + 1:
        raise ValueError("The factor design matrix is rank deficient.")
    alphas = coefficients[0]
    residuals = y - x @ coefficients

    # Residual covariance uses T-K-1; centered factor covariance uses T.
    sigma = residuals.T @ residuals / (t - k - 1)
    factor_mean = factors.mean(axis=0)
    centered = factors - factor_mean
    omega = centered.T @ centered / t

    if np.linalg.matrix_rank(sigma) != n:
        raise ValueError("Residual covariance is singular; GRS is undefined.")
    if np.linalg.matrix_rank(omega) != k:
        raise ValueError("Factor covariance is singular; GRS is undefined.")

    # Solve linear systems instead of explicitly inverting covariance matrices.
    alpha_quad = alphas @ np.linalg.solve(sigma, alphas)
    factor_quad = factor_mean @ np.linalg.solve(omega, factor_mean)
    df1, df2 = n, t - n - k
    statistic = float(t * df2 / (n * (t - k - 1)) * alpha_quad / (1 + factor_quad))
    pvalue = float(f.sf(statistic, df1, df2))

    return {
        "T_months": t,
        "N_portfolios": n,
        "K_factors": k,
        "GRS_F": statistic,
        "DF1": df1,
        "DF2": df2,
        "P_value": pvalue,
        "Reject_5pct": pvalue < SIGNIFICANCE,
        "Mean_Abs_Alpha_Monthly_Pct": float(np.abs(alphas).mean() * 100),
    }


def main():
    portfolios = load_monthly_csv("ff_25_portfolios.csv")
    factors = load_monthly_csv("ff_factors.csv")
    if portfolios.shape[1] != 25 or not portfolios.columns.is_unique:
        raise ValueError("Expected 25 distinct size/book-to-market portfolios.")

    rows = []
    for sample, start, end in SAMPLES:
        excess, fac = select_sample(portfolios, factors, start, end)
        for model, columns in MODELS.items():
            rows.append({
                "Sample": sample,
                "Start": start,
                "End": end,
                "Model": model,
                **grs_test(excess, fac[columns]),
            })

    results = pd.DataFrame(rows)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT, index=False)
    print("--- Classical GRS Test: Joint Zero Alphas ---")
    print(results.to_string(index=False, float_format=lambda v: f"{v:.6g}"))
    print("\nNull: all 25 portfolio alphas equal zero.")
    print("Classical F reference distribution; not HAC-robust.")
    print("Each model/sample p-value is reported separately, without adjustment.")
    print(f"\nResults saved to {OUTPUT}")


if __name__ == "__main__":
    main()
