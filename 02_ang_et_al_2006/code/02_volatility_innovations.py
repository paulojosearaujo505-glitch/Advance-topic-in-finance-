"""Replicate Ang et al. (2006), Figure 1 and Section I.B.1 diagnostics.

Run 01_fetch_volatility_data.py first. FRED closing values are in index
points. A change from 20 to 25 is +5 points (0.05 in decimal units),
not a 25% relative percentage change. The paper uses first differences
as a proxy for volatility innovations, not directly observed shocks.
"""
from pathlib import Path

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUT = ROOT / "output"


def load_levels(filename, series):
    data = pd.read_csv(DATA / filename, parse_dates=["Date"])
    data = data.set_index("Date").sort_index()
    levels = pd.to_numeric(data[series], errors="raise")
    if levels.empty or levels.index.has_duplicates:
        raise ValueError(f"{series}: missing data or duplicate dates")
    if not levels.between(0, float("inf"), inclusive="neither").all():
        raise ValueError(f"{series}: invalid volatility levels")
    return levels


def make_changes(levels):
    """Difference consecutive available trading-day closes, not calendar days."""
    return pd.DataFrame({
        "Level_decimal": levels / 100,
        "Delta_decimal": levels.diff() / 100,
    })


def diagnostics(levels):
    """Use the original sample only; the initial difference is unavailable."""
    changes = levels.diff().dropna()
    return {
        "Level observations": len(levels),
        "Change observations": len(changes),
        "Mean level (points)": levels.mean(),
        "SD level (points)": levels.std(),
        "Lag-1 autocorrelation (level)": levels.autocorr(lag=1),
        "Mean change (points)": changes.mean(),
        "SD change (points)": changes.std(),
        "Lag-1 autocorrelation (change)": changes.autocorr(lag=1),
    }


def plot_original(original):
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(original.index, original / 100, color="#174a79", linewidth=0.8)
    ax.set(title="Historical implied market volatility (VXO), 1986–2000",
           xlabel="Date", ylabel="Annualized implied volatility (decimal)",
           ylim=(0, max(1.0, float(original.max() / 100) * 1.03)))
    ax.grid(axis="y", alpha=0.2)
    fig.tight_layout()
    fig.savefig(OUTPUT / "figure_1_vxo_1986_2000.png", dpi=200)
    plt.close(fig)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    vxo = load_levels("vxo_daily.csv", "VXOCLS")
    vix = load_levels("vix_daily.csv", "VIXCLS")
    original = vxo.loc["1986-01-01":"2000-12-31"]
    if original.empty or original.index[0].year != 1986 or original.index[-1].year != 2000:
        raise ValueError("Incomplete original VXO sample.")
    make_changes(vxo).to_csv(DATA / "vxo_daily_changes.csv", index_label="Date")
    make_changes(vix).to_csv(DATA / "vix_daily_changes.csv", index_label="Date")

    stats = diagnostics(original)
    paper = {
        "Mean level (points)": 20.5,
        "SD level (points)": 7.85,
        "Lag-1 autocorrelation (level)": 0.94,
        "SD change (points)": 2.65,
        "Lag-1 autocorrelation (change)": -0.0001,
    }
    table = pd.DataFrame({"Replication": pd.Series(stats),
                          "Paper": pd.Series(paper)})
    table["Difference"] = table["Replication"] - table["Paper"]
    print("--- Original VXO sample: 1986-2000 ---")
    print(table.to_string(float_format=lambda x: f"{x:.6f}", na_rep="—"))
    table.to_csv(OUTPUT / "vxo_diagnostics.csv", index_label="Statistic")
    plot_original(original)
    print("Saved: output/vxo_diagnostics.csv")
    print("Saved: output/figure_1_vxo_1986_2000.png")
    print("Separate daily change datasets saved to data/.")


if __name__ == "__main__":
    main()
