# Replicating and Extending Fama and French (1993): U.S. Equity Returns, 1963–2025

**Author:** Paulo Jose Araujo  
**Affiliation:** University of Macau  
**Date:** December 2026

## Abstract

I examine the performance of the Capital Asset Pricing Model (CAPM) and Fama–French three-factor model (FF3) using monthly returns on 25 U.S. size and book-to-market portfolios. I reproduce the original equity sample (July 1963–December 1991) and extend the analysis through December 2025 using updated data from Kenneth French's Data Library. In the original period, adding size and value factors decreases the mean absolute monthly pricing error from 0.257% to 0.094%. This improvement remains visible in later samples, although the three-factor model does not uniformly eliminate pricing errors. Classical Gibbons–Ross–Shanken (GRS) tests reject FF3 in the extension, while asymptotic HAC-robust joint Wald tests reject it in every period. Circular block bootstrap calibration produces materially less extreme p-values: the original and modern (2008–2025) FF3 samples are not rejected under any of the four bootstrap specifications, but the full extension is rejected under three of four. HAC structural-break tests also provide evidence that some factor exposures change after 1991. These results distinguish improvements in pricing fit from model validity, and demonstrate the sensitivity of joint inference to finite-sample calibration.

## 1. Introduction

The CAPM (Sharpe, 1964; Lintner, 1965) relates expected excess returns to market exposure. Fama and French (1993) document common variation in returns and show how including size and book-to-market factors can improve the description of stock returns. Their study also considers bond portfolios and bond-market factors; this project focuses on the equity component and the three stock-market factors, rather than reproducing the entire five-factor stock-and-bond analysis.

The research question is whether adding SMB and HML improves the explanation of portfolio returns in the original sample and in subsequent decades, and whether conclusions survive alternative methods of statistical inference. This motivates three related questions:

1. Does FF3 reduce pricing errors relative to CAPM?
2. Are the estimated factor exposures stable across the original and later samples?
3. Does evidence of model rejection persist after accounting for temporal dependence, multiple portfolio tests and finite-sample uncertainty?

## 2. Data and empirical design

### 2.1 Data and samples

I use the [Kenneth French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), specifically the monthly value-weighted 25 portfolios formed on size and book-to-market equity and the accompanying [three research factors](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_factors.html). Returns are converted from percentage points to decimals before estimation. Portfolio excess returns are calculated by subtracting the supplied risk-free return (RF). The library reports a one-month Treasury bill proxy: Ibbotson Associates through May 2024, then the ICE BofA US 1-Month Treasury Bill Index.

| Sample | Dates, inclusive | Monthly observations |
|---|---|---:|
| Original | July 1963–December 1991 | 342 |
| Full extension | January 1992–December 2025 | 408 |
| Early extension | January 1992–December 2007 | 192 |
| Modern | January 2008–December 2025 | 216 |

The extension starts immediately after the original estimation window; it is not a literal post-publication sample because the paper appeared in 1993. The regressions are re-estimated within each period, so this is a temporal extension rather than a fixed-coefficient out-of-sample forecasting exercise. The full extension overlaps its two constituent subperiods, and their results are not independent.

The download is capped at December 2025 but does not pin the historical data vintage. French's library has revised historical series, including its switch to CRSP's CIZ return construction with the January 2025 release. Thus the original-period exercise is a replication using updated data, not an exact numerical reconstruction of the data available in 1993.

### 2.2 Time-series models

For each portfolio i and month t, the models are:

$$
\text{CAPM:}\quad R_{i,t}-R_{f,t}=\alpha_i+\beta_{i,M}(Mkt-RF)_t+\varepsilon_{i,t}
$$

$$
\text{FF3:}\quad R_{i,t}-R_{f,t}=\alpha_i+\beta_{i,M}(Mkt-RF)_t+\beta_{i,S}SMB_t+\beta_{i,H}HML_t+\varepsilon_{i,t}.
$$

SMB (Small Minus Big) represents the return difference between small- and large-stock portfolios; HML (High Minus Low) represents the return difference between high- and low-book-to-market portfolios. The intercept is an estimated pricing error, while factor loadings measure return sensitivities. Changes in loadings are not themselves evidence of changes in the mean factor premiums.

I estimate each regression by OLS and report conventional and Newey–West (1987) standard errors, using Bartlett weights and maximum lags of six and twelve months for HAC inference. To address multiple individual alpha tests, I apply Holm's (1979) step-down procedure at a 5% family-wise error level separately to the 25 portfolio p-values for each model, sample and HAC bandwidth. This does not adjust for selection across models, periods, or bandwidths.

### 2.3 Joint tests of model pricing errors

The joint null is that all 25 intercepts equal zero. I compare three approaches:

- **Classical GRS:** The statistic uses the full OLS residual covariance and the centered factor covariance, with the normalization described by Kamstra and Shi (2024). Its finite-sample F reference distribution requires strong classical assumptions, including i.i.d. multivariate-normal errors with constant covariance conditional on the factors.
- **HAC joint Wald:** The test uses the full 25-by-25 Newey–West intercept covariance matrix, including off-diagonal terms to account for cross-portfolio dependence. The statistic is the quadratic form of the estimated intercept vector with the inverse covariance matrix and is evaluated against an asymptotic chi-square distribution with 25 degrees of freedom.
- **Circular pairs-block bootstrap (Politis and Romano, 1992):** I impose the null in the empirical regression by subtracting the fitted intercept vector from excess returns. I then resample contiguous monthly rows, keeping all portfolio returns and contemporaneous factors together, with circular wraparound. Alphas and their HAC covariance are re-estimated in each draw. I use block lengths of 12 and 24 months, 1,999 draws per model/sample/block-length combination and seed 2026. The bootstrap p-value is the number of simulated Wald statistics at least as large as the observed statistic, plus one, divided by 2,000.

All joint test comparisons use the same balanced monthly panels and re-estimate both CAPM and FF3 on each sample. The joint-test p-values are reported without a further multiple-testing adjustment across specifications. The bootstrap is a sensitivity analysis, not an exact finite-sample test.

### 2.4 Factor-loading stability

Using observations from July 1963 through December 2025, I estimate FF3 with a dummy D equal to one from January 1992 onward. The model permits both the intercept and each loading to change:

$$
r^e_{i,t}=\alpha_i+\boldsymbol{\beta}_i^{\prime}f_t+
D_t(\delta_i+\boldsymbol{\gamma}_i^{\prime}f_t)+\varepsilon_{i,t}.
$$

For each portfolio I test the joint null that all three loading shifts equal zero and separately test whether the intercept shift is zero. Both tests use HAC(6) and HAC(12); Holm adjustment is applied across 25 portfolios within each null and bandwidth. The break date is chosen to separate the original sample from its extension, not to estimate a causal effect of publication.

## 3. Results

### 3.1 Economic magnitude of pricing errors

**Table 1. Mean absolute monthly alpha (percent)**

| Sample | CAPM | FF3 |
|---|---:|---:|
| Original | 0.2569 | 0.0938 |
| Full extension | 0.1532 | 0.1154 |
| Early extension | 0.3971 | 0.1772 |
| Modern | 0.2041 | 0.1032 |

Source: `output/grs_test_results.csv`. Values are average absolute estimated monthly intercepts across the 25 portfolios, expressed in percent.

FF3 reduces mean absolute pricing errors in every sample. The original period shows a particularly large reduction. For example, the estimated monthly alpha of SMALL HiBM (small, high book-to-market) falls from approximately 0.54% under CAPM to 0.06% under FF3. Its HAC(12) p-value rises from 0.0290 to 0.3474. However, the original-sample SMALL LoBM (small, low book-to-market) FF3 alpha remains negative at about -0.37% per month, with a HAC(12) p-value of 0.0035 before multiple-testing adjustment. Thus the additional factors improve pricing fit without eliminating every individual pricing error.

FF3 pricing errors increase in the early extension and decline again in the modern period. The mean absolute alpha is 0.1772% per month during 1992–2007 versus 0.1032% during 2008–2025. This pattern does not support a monotonic deterioration of FF3.

### 3.2 Individual alpha tests and multiple comparisons

**Table 2. Number of individually significant alphas at 5%, before → after Holm adjustment**

| Model and sample | HAC(6) | HAC(12) |
|---|---:|---:|
| CAPM, original | 10 → 3 | 9 → 2 |
| FF3, original | 3 → 1 | 3 → 0 |
| FF3, full extension | 6 → 1 | 7 → 1 |
| FF3, early extension | 7 → 1 | 8 → 2 |
| FF3, modern | 2 → 0 | 2 → 0 |

Source: `output/multiple_testing_summary.csv`. Each cell refers to a family of 25 individual portfolio alpha tests, and the original FF3 subperiod is counted only once. CAPM multiple-testing results are available for the original period only.

The correction substantially reduces the number of significant individual alphas. In the original sample CAPM has more rejected zero-alpha hypotheses than FF3 under either HAC bandwidth. In the modern FF3 sample, no individual alpha survives either Holm correction. This concerns the significance of individual tests, not the joint adequacy of the model.

### 3.3 Classical and HAC-robust joint tests

**Table 3. Joint zero-alpha test p-values**

| Sample | Model | GRS | HAC Wald(6) | HAC Wald(12) |
|---|---|---:|---:|---:|
| Original | CAPM | 0.003964 | 1.986e-6 | 3.373e-9 |
| Original | FF3 | 0.084932 | 0.015260 | 0.000819 |
| Full extension | CAPM | 3.875e-8 | 5.279e-14 | 1.685e-19 |
| Full extension | FF3 | 9.065e-8 | 1.282e-12 | 1.402e-17 |
| Early extension | CAPM | 2.850e-8 | 1.511e-20 | 8.900e-41 |
| Early extension | FF3 | 3.063e-6 | 2.006e-34 | 7.401e-75 |
| Modern | CAPM | 0.026054 | 3.948e-7 | 6.968e-12 |
| Modern | FF3 | 0.036672 | 1.738e-5 | 2.561e-7 |

Sources: `output/grs_test_results.csv` and `output/hac_joint_alpha_results.csv`. Scientific notation is used for small p-values.

At 5%, the classical GRS test rejects CAPM in all four samples but does not reject original-period FF3. In each extension sample, both models are rejected. The asymptotic HAC joint Wald tests reject both models in all four samples at both bandwidths.

The absence of individually significant modern FF3 alphas after Holm adjustment is not inconsistent with a joint rejection: the joint statistic combines pricing errors and their covariance. However, with 25 restrictions and only 192 or 216 months in the shorter windows, the chi-square approximation can be inaccurate. I therefore examine bootstrap-calibrated inference rather than treating the extremely small asymptotic p-values as definitive.

### 3.4 Circular block bootstrap robustness

**Table 4. Bootstrap-calibrated joint Wald p-values**

| Sample | Model | 12-month block, HAC(6) | 12-month block, HAC(12) | 24-month block, HAC(6) | 24-month block, HAC(12) |
|---|---|---:|---:|---:|---:|
| Original | CAPM | 0.0465 | 0.0955 | 0.0745 | 0.1380 |
| Original | FF3 | 0.3370 | 0.4605 | 0.3270 | 0.4450 |
| Full extension | CAPM | 0.0045 | 0.0115 | 0.0130 | 0.0350 |
| Full extension | FF3 | 0.0085 | 0.0205 | 0.0220 | 0.0545 |
| Early extension | CAPM | 0.0980 | 0.1150 | 0.1780 | 0.2055 |
| Early extension | FF3 | 0.0585 | 0.0430 | 0.1185 | 0.1120 |
| Modern | CAPM | 0.3175 | 0.4325 | 0.3665 | 0.4660 |
| Modern | FF3 | 0.4465 | 0.6540 | 0.4975 | 0.6445 |

Source: `output/block_bootstrap_results.csv`. Each p-value is based on 1,999 draws, with a minimum attainable value of 0.0005. The four columns are sensitivity specifications, not four independent experiments.

Bootstrap calibration materially changes the interpretation of the asymptotic Wald results. Original-period FF3 is not rejected under any specification, consistent with the classical GRS test. Original CAPM is rejected under only one of four specifications (p = 0.0465).

Over the full extension, CAPM is rejected in all four specifications and FF3 in three of four. FF3's fourth p-value (0.0545) is close to the 5% threshold. Evidence of pricing errors therefore persists most clearly over the longer extension, although it is sensitive to calibration for FF3.

In the early extension, only one FF3 specification rejects, at p = 0.0430, and none of the CAPM specifications rejects. In the modern sample, neither model is rejected by any of the four bootstrap specifications. These results suggest that finite-sample effects may contribute to the unusually strong asymptotic rejections. They do not prove that the models correctly price every portfolio or that the bootstrap is free of distortion.

Monte Carlo uncertainty also matters around 0.05: with 1,999 draws, the approximate simulation standard error around this probability is 0.005. Isolated results just above or below 5% should not be overinterpreted.

### 3.5 Structural changes in factor exposures

**Table 5. Number of portfolios rejecting structural stability, before → after Holm correction**

| Null hypothesis | HAC(6) | HAC(12) |
|---|---:|---:|
| All three loading shifts equal zero | 13 → 6 | 11 → 6 |
| Intercept shift equals zero | 1 → 0 | 0 → 0 |

Source: `output/structural_break_results.csv` and `output/multiple_testing_summary.csv`. There are 25 tests per cell. The equal counts of six do not, by themselves, demonstrate identical sets of rejecting portfolios.

Several portfolios exhibit evidence of changing factor exposures after 1991, even after correction. By contrast, no intercept-shift null is rejected after correction. This is evidence against universal stability of factor loadings, not proof that publication caused the changes or that the premiums associated with SMB and HML have declined.

The estimated FF3 subperiod averages further illustrate that exposure patterns are not monotonic:

| FF3 subperiod | Mean SMB loading | Mean HML loading | Mean adjusted R² |
|---|---:|---:|---:|
| Original | 0.5582 | 0.2175 | 0.9336 |
| Early extension | 0.5209 | 0.4067 | 0.8650 |
| Modern | 0.6394 | 0.2889 | 0.9221 |

Source: `output/subperiod_summary.csv`. These descriptive averages do not isolate changes in factor means, market composition or other economic mechanisms.

## 4. Conclusion and limitations

The main finding is that the three-factor model reduces mean absolute pricing errors relative to CAPM in all four studied samples. This is consistent with the usefulness of size and book-to-market exposures in describing equity returns.

The evidence regarding exact pricing is less uniform. Classical GRS does not reject original-sample FF3 but rejects both models over the extension. HAC Wald tests produce strong rejections across all samples; bootstrap calibration substantially moderates this evidence. The strongest and most persistent bootstrap evidence against joint zero alphas is in the full 1992–2025 extension, whereas the early and modern subperiods produce much weaker evidence. These distinctions matter: reducing pricing errors is not equivalent to establishing that a model prices all assets correctly.

The structural-break results support changes in some portfolio exposures rather than a general claim of declining factor premiums. A direct test of changes in the means of SMB and HML would be needed to substantiate a factor-premium decay hypothesis.

Several limitations remain. The test portfolios and factors are drawn from related size and book-to-market sorts, so the analysis is not a broad independent test across all asset classes; the data vintage is not frozen; the dates and bandwidths are specification choices; the bootstrap assumes approximate stationarity and weak dependence within each period and may be sensitive to block length; and Holm correction is family-specific. None of the tests identifies a causal mechanism. A useful extension would test additional asset groups or compare profitability and investment factors in a matched-sample design.

## 5. Reproducibility and supporting outputs

The numbers above were obtained from the completed Codespaces runs using data truncated at December 2025. Run the following, from the repository root, with Python, pandas, NumPy, SciPy, statsmodels and matplotlib installed:

```bash
python 01_fama_french_1993/code/03_fetch_ff_data.py
python 01_fama_french_1993/code/06_capm_regressions.py
python 01_fama_french_1993/code/07_ff3_regressions.py
python 01_fama_french_1993/code/09_ff3_extension.py
python 01_fama_french_1993/code/11_structural_break_test.py
python 01_fama_french_1993/code/13_subperiod_analysis.py
python 01_fama_french_1993/code/15_multiple_testing.py
python 01_fama_french_1993/code/16_grs_test.py
python 01_fama_french_1993/code/17_hac_joint_alpha_test.py
python 01_fama_french_1993/code/18_block_bootstrap.py
```

The scripts save detailed and summary results in `01_fama_french_1993/output/`, including the per-portfolio CAPM, FF3 and structural regression CSVs, `multiple_testing_results.csv`, `multiple_testing_summary.csv`, `grs_test_results.csv`, `hac_joint_alpha_results.csv` and `block_bootstrap_results.csv`. The full-precision generated CSVs, rather than rounded terminal output, should be used for further calculations. Rerunning the live download may produce different values if historical observations are revised.

Existing plots of alphas, rolling betas and cumulative factor returns may be useful supplementary diagnostics, but the inferential conclusions in this memo are based on the verified regression and test results above.

## References

- Fama, E. F., & French, K. R. (1993). Common risk factors in the returns on stocks and bonds. *Journal of Financial Economics, 33*(1), 3–56. [DOI](https://doi.org/10.1016/0304-405X(93)90023-5).
- French, K. R. [Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) and [Description of Fama/French Factors](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_factors.html).
- Gibbons, M. R., Ross, S. A., & Shanken, J. (1989). A test of the efficiency of a given portfolio. *Econometrica, 57*(5), 1121–1152. [DOI](https://doi.org/10.2307/1913625).
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics, 6*(2), 65–70.
- Kamstra, M. J., & Shi, R. (2024). Testing and ranking of asset pricing models using the GRS statistic. *Journal of Risk and Financial Management, 17*(4), 168. [DOI](https://doi.org/10.3390/jrfm17040168).
- Lintner, J. (1965). The valuation of risk assets and the selection of risky investments in stock portfolios and capital budgets. *The Review of Economics and Statistics, 47*(1), 13–37.
- Newey, W. K., & West, K. D. (1987). A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix. *Econometrica, 55*(3), 703–708.
- Politis, D. N., & Romano, J. P. (1992). A circular block-resampling procedure for stationary data. In R. LePage & L. Billard (Eds.), *Exploring the Limits of Bootstrap* (pp. 263–270). Wiley. [Technical report](https://statistics.stanford.edu/technical-reports/circular-block-resampling-procedure-stationary-data).
- Sharpe, W. F. (1964). Capital asset prices: A theory of market equilibrium under conditions of risk. *The Journal of Finance, 19*(3), 425–442.
