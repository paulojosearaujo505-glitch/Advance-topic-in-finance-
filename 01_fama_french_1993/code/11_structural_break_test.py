"""
HAC-Robust Structural Break Tests: Fama-French Three-Factor Model
Author: Paulo Jose Araujo

Tests for a post-1991 shift in the intercept and factor loadings for all
25 Size/Book-to-Market portfolios. Reports Newey-West HAC inference with
6- and 12-month maximum lags, including joint Wald tests of all three
factor-loading interaction terms.
"""

import os
import numpy as np
import pandas as pd
import statsmodels.api as sm

# --- 1. Configuration and data ---
START_DATE = '1963-07-01'
BREAK_DATE = '1992-01-01'
SAMPLE_END_DATE = '2025-12-31'
HAC_LAGS = (6, 12)
OUTPUT_PATH = '01_fama_french_1993/output/structural_break_results.csv'

portfolios_df = pd.read_csv(
    '01_fama_french_1993/data/ff_25_portfolios.csv',
    index_col='Date',
    parse_dates=True
)
factors_df = pd.read_csv(
    '01_fama_french_1993/data/ff_factors.csv',
    index_col='Date',
    parse_dates=True
)

# Sort, remove duplicate dates, apply the common sample, and align.
portfolios_df = portfolios_df.sort_index()
factors_df = factors_df.sort_index()
portfolios_df = portfolios_df[~portfolios_df.index.duplicated(keep='first')]
factors_df = factors_df[~factors_df.index.duplicated(keep='first')]
portfolios_df = portfolios_df.loc[START_DATE:SAMPLE_END_DATE]
factors_df = factors_df.loc[START_DATE:SAMPLE_END_DATE]
common_dates = portfolios_df.index.intersection(factors_df.index)
portfolios_df = portfolios_df.loc[common_dates]
factors_df = factors_df.loc[common_dates]

if portfolios_df.empty or factors_df.empty:
    raise ValueError("No observations found in the configured sample period.")

# Portfolio returns are converted to excess returns using the risk-free rate.
excess_returns_df = portfolios_df.sub(factors_df['RF'], axis=0)

# --- 2. Construct the pooled-break regression design ---
post_break = (excess_returns_df.index >= BREAK_DATE).astype(int)
X = pd.DataFrame(index=excess_returns_df.index)
X['const'] = 1.0
X['Mkt-RF'] = factors_df['Mkt-RF']
X['SMB'] = factors_df['SMB']
X['HML'] = factors_df['HML']
X['Dummy'] = post_break
X['Dummy_MktRF'] = post_break * factors_df['Mkt-RF']
X['Dummy_SMB'] = post_break * factors_df['SMB']
X['Dummy_HML'] = post_break * factors_df['HML']

# Restriction matrix for the joint null that all three factor loadings are stable.
interaction_names = ['Dummy_MktRF', 'Dummy_SMB', 'Dummy_HML']
restriction = np.zeros((3, len(X.columns)))
for row, name in enumerate(interaction_names):
    restriction[row, X.columns.get_loc(name)] = 1.0

# --- 3. Estimate each portfolio and test structural changes ---
results = []

for portfolio in excess_returns_df.columns:
    regression_data = pd.concat(
        [excess_returns_df[portfolio].rename('excess_return'), X],
        axis=1
    ).dropna()

    y = regression_data['excess_return']
    x = regression_data[X.columns]
    ols = sm.OLS(y, x).fit()
    hac_models = {
        lag: sm.OLS(y, x).fit(
            cov_type='HAC',
            cov_kwds={'maxlags': lag}
        )
        for lag in HAC_LAGS
    }

    row = {
        'Portfolio': portfolio,
        'N': int(ols.nobs),
        'Pre_Alpha': ols.params['const'],
        'Post_Alpha': ols.params['const'] + ols.params['Dummy'],
        'Alpha_Shift': ols.params['Dummy'],
        'Pre_Beta_Mkt': ols.params['Mkt-RF'],
        'Post_Beta_Mkt': ols.params['Mkt-RF'] + ols.params['Dummy_MktRF'],
        'Mkt_Beta_Shift': ols.params['Dummy_MktRF'],
        'Pre_Beta_SMB': ols.params['SMB'],
        'Post_Beta_SMB': ols.params['SMB'] + ols.params['Dummy_SMB'],
        'SMB_Beta_Shift': ols.params['Dummy_SMB'],
        'Pre_Beta_HML': ols.params['HML'],
        'Post_Beta_HML': ols.params['HML'] + ols.params['Dummy_HML'],
        'HML_Beta_Shift': ols.params['Dummy_HML'],
        'R_squared': ols.rsquared,
    }

    for lag, robust_model in hac_models.items():
        row[f'Alpha_Shift_HAC{lag}_tstat'] = robust_model.tvalues['Dummy']
        row[f'Alpha_Shift_HAC{lag}_pvalue'] = robust_model.pvalues['Dummy']

        for term in interaction_names:
            short_name = term.replace('Dummy_', '')
            row[f'{short_name}_Shift_HAC{lag}_tstat'] = robust_model.tvalues[term]
            row[f'{short_name}_Shift_HAC{lag}_pvalue'] = robust_model.pvalues[term]

        # HAC-robust joint Wald test: H0 is that all three loading shifts are zero.
        joint_test = robust_model.wald_test(restriction)
        row[f'Joint_Loadings_Wald_HAC{lag}'] = float(
            np.asarray(joint_test.statistic).squeeze()
        )
        row[f'Joint_Loadings_pvalue_HAC{lag}'] = float(joint_test.pvalue)

    results.append(row)

# --- 4. Save and summarize ---
results_df = pd.DataFrame(results).set_index('Portfolio')
os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
results_df.to_csv(OUTPUT_PATH)

print('--- HAC-Robust Structural Break Tests: All 25 Portfolios ---')
print(f'Sample: {START_DATE} to {SAMPLE_END_DATE}')
print(f'Break date: {BREAK_DATE}')
print(f'Results saved to {OUTPUT_PATH}')
print('\n--- Joint factor-loading break tests ---')
summary_columns = [
    'Joint_Loadings_pvalue_HAC6',
    'Joint_Loadings_pvalue_HAC12',
    'Alpha_Shift_HAC6_pvalue',
    'Alpha_Shift_HAC12_pvalue',
]
print(results_df[summary_columns].round(4).to_string())
print('\n--- Number of portfolios rejecting each null at 5% ---')
for column in summary_columns:
    count = int((results_df[column] < 0.05).sum())
    print(f'{column}: {count} of {len(results_df)}')
