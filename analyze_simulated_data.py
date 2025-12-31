#!/usr/bin/env python3
"""
Practice Analysis on SIMULATED Data
This demonstrates what results would look like if hypotheses were supported
"""

import pandas as pd
import statsmodels.formula.api as smf
import numpy as np

print("="*100)
print("PRACTICE: Running Analysis on Simulated Data")
print("="*100)
print()

# Load simulated datasets
scenarios = {
    'Null Hypothesis': 'simulations/data_null_hypothesis.csv',
    'H3a: Aspirations Effect': 'simulations/data_aspirations_effect.csv',
    'H3b: Trauma Effect': 'simulations/data_trauma_effect.csv',
    'Complex Moderation': 'simulations/data_complex_moderation.csv'
}

for scenario_name, file_path in scenarios.items():
    print(f"\n{'='*100}")
    print(f"SCENARIO: {scenario_name}")
    print('='*100)

    # Load data
    df = pd.read_csv(file_path)

    # Create dummy variables
    df['hazara'] = (df['ethnicity'] == 'Hazara').astype(int)
    df['tajik'] = (df['ethnicity'] == 'Tajik').astype(int)
    df['uzbek'] = (df['ethnicity'] == 'Uzbek').astype(int)
    # Pashtun is reference (all dummies = 0)

    # Run regression with interactions
    formula = 'happiness ~ income + hazara + tajik + uzbek + income:hazara + income:tajik + income:uzbek'
    model = smf.ols(formula, data=df).fit(cov_type='HC3')  # Robust SEs

    # Display results
    print("\nRegression Results:")
    print("-" * 100)
    print(f"{'Variable':<25} {'Coefficient':>12} {'Std Error':>12} {'t-stat':>10} {'p-value':>10}")
    print("-" * 100)

    key_vars = ['income', 'hazara', 'tajik', 'uzbek', 'income:hazara', 'income:tajik', 'income:uzbek']
    for var in key_vars:
        if var in model.params.index:
            coef = model.params[var]
            se = model.bse[var]
            t = model.tvalues[var]
            p = model.pvalues[var]
            sig = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.10 else ''
            print(f"{var:<25} {coef:>12.4f} {se:>12.4f} {t:>10.3f} {p:>10.4f} {sig}")

    print("-" * 100)
    print(f"R-squared: {model.rsquared:.4f}")
    print(f"N: {len(df):,}")

    # Calculate marginal effects
    beta_income = model.params['income']
    beta_haz_int = model.params.get('income:hazara', 0)
    beta_taj_int = model.params.get('income:tajik', 0)
    beta_uzb_int = model.params.get('income:uzbek', 0)

    print("\nMarginal Effects:")
    print("-" * 100)
    print(f"Pashtun (reference): {beta_income:.4f}")
    print(f"Hazara:              {beta_income + beta_haz_int:.4f}")
    print(f"Tajik:               {beta_income + beta_taj_int:.4f}")
    print(f"Uzbek:               {beta_income + beta_uzb_int:.4f}")

    # Interpretation
    print("\nInterpretation:")
    print("-" * 100)
    if abs(beta_haz_int) < 0.01 and model.pvalues.get('income:hazara', 1) > 0.10:
        print("✓ NO ethnic moderation - income affects all groups equally")
    elif beta_haz_int < -0.01 and model.pvalues.get('income:hazara', 1) < 0.10:
        print("✓ H3a SUPPORTED - Aspirations effect (Hazara weaker)")
        print(f"  → Income effect {abs(beta_haz_int/beta_income)*100:.1f}% WEAKER for Hazaras")
    elif beta_haz_int > 0.01 and model.pvalues.get('income:hazara', 1) < 0.10:
        print("✓ H3b SUPPORTED - Trauma/buffer effect (Hazara stronger)")
        print(f"  → Income effect {(beta_haz_int/beta_income)*100:.1f}% STRONGER for Hazaras")

print("\n" + "="*100)
print("PRACTICE COMPLETE")
print("="*100)
print()
print("Key Takeaway:")
print("  - These are SIMULATED datasets showing different causal mechanisms")
print("  - Your REAL data shows the Null Hypothesis pattern (no moderation)")
print("  - Use simulations to understand what different results would mean")
print("  - NEVER modify real research data to match desired results!")
print("="*100)
