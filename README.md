# Empirical Finance & Research Replication Portfolio

**Paulo Jose Araujo** · Master's student in Finance, University of Macau

## Overview

This repository documents my independent research in empirical asset pricing, financial econometrics, and macro-finance. I replicate foundational studies, extend their empirical analyses to new samples, and investigate the sensitivity of their findings to alternative estimation and inference methods.

The aim is not simply to reproduce published results, but to understand the economic questions, assess the robustness of the evidence, and communicate the findings through transparent, reproducible research.

## Research projects

| Study | Research focus | Status |
| :--- | :--- | :--- |
| [Fama & French (1993)](01_fama_french_1993/) | Common risk factors, portfolio pricing errors, and factor stability over time | Completed |
| [Ang et al. (2006)](02_ang_et_al_2006/) | Volatility and the cross-section of expected stock returns | In progress |
| [Schularick & Taylor (2012)](03_schularick_taylor_2012/) | Credit booms, financial crises, and macro-financial dynamics | Planned |
| [Idiosyncratic volatility in cryptocurrency markets](04_extension_ivol_crypto/) | Extension of equity-market volatility research to digital assets | Planned |

## Featured research: Fama & French (1993)

**Replicating and extending the three-factor model using U.S. equity returns, 1963–2025.**

The completed equity replication compares CAPM and FF3 across 25 size and book-to-market portfolios. It extends the original sample through December 2025 and examines model performance across multiple periods.

The analysis incorporates Newey–West HAC inference, Holm–Bonferroni multiple-testing correction, structural-break analysis, GRS and joint Wald tests, and circular block bootstrap calibration. The results demonstrate how conclusions about asset-pricing models can change under different inference procedures.

- [Research memo](01_fama_french_1993/paper/research_memo.md) — methodology, results, interpretation, and limitations.
- [Empirical results](01_fama_french_1993/output/) — regression estimates, statistical tests, and supporting figures.
- [Reproduction instructions](01_fama_french_1993/README.md) — dependencies and one-command research workflow.

## Research standards

- **Reproducibility:** documented data sources, pinned direct dependencies, and a tested automated pipeline for the completed study.
- **Econometric rigor:** explicit model specifications, robustness checks, and careful interpretation of statistical evidence.
- **Transparency:** accessible code, empirical outputs, research memos, and acknowledgment of methodological and data limitations.

## Tools

Python · pandas · NumPy · SciPy · statsmodels · matplotlib · Git/GitHub
