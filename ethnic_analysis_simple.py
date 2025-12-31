#!/usr/bin/env python3
"""
BA THESIS ANALYSIS: Ethnic Identity Moderation - Simplified Robust Version
"""

import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

pd.set_option('display.max_columns', None)
pd.set_option('display.width', 200)

print("="*100)
print("BA THESIS: ETHNIC IDENTITY MODERATION ANALYSIS - AFGHANISTAN 2014-2019")
print("="*100)
print()

# Create results directory
Path("results").mkdir(exist_ok=True)

################################################################################
# STEP 1: LOAD AND PREPARE DATA
################################################################################

print("STEP 1: Data Preparation")
print("-" * 100)

# Load data
df = pd.read_stata("final_replication_data_Asia Foundation.dta")
print(f"Original dataset: {len(df):,} observations")

# Filter years 2014-2019 (exclude 2021)
df = df[(df['year'] >= 2014) & (df['year'] <= 2019)]
print(f"After filtering 2014-2019: {len(df):,} observations")

# Create household size variable
df['hhsize'] = df['z11']

# Create ethnic group labels
df['ethnic_group'] = 'Other'
df.loc[df['pashtun'] == 1, 'ethnic_group'] = 'Pashtun'
df.loc[df['tajik'] == 1, 'ethnic_group'] = 'Tajik'
df.loc[df['hazara'] == 1, 'ethnic_group'] = 'Hazara'
df.loc[df['uzbek'] == 1, 'ethnic_group'] = 'Uzbek'

print("\nEthnic composition:")
print(df['ethnic_group'].value_counts())
print("\nMean happiness by ethnicity:")
print(df.groupby('ethnic_group')['happiness_ordered'].mean().sort_values(ascending=False))
print("\nMean income by ethnicity:")
print(df.groupby('ethnic_group')['income_cat9'].mean().sort_values(ascending=False))
print()

################################################################################
# STEP 2: DESCRIPTIVE STATISTICS
################################################################################

print("\n" + "="*100)
print("STEP 2: DESCRIPTIVE STATISTICS")
print("="*100)

# Overall statistics
print("\nTable 1A: Overall Descriptive Statistics (2014-2019)")
print("-" * 100)

desc_vars = ['happiness_ordered', 'income_cat9', 'hazara', 'tajik', 'pashtun', 'uzbek',
             'financialhh', 'physicalchh', 'wellbeing_hh', 'food_quality',
             'corruption_dlife', 'nmood', 'sdemocracy', 'trust_gov',
             'primary_edu', 'secondary_edu', 'higher_edu',
             'age2635', 'age3645', 'age4655', 'age55over',
             'gender', 'married', 'hhsize', 'electricity', 'info_tv', 'info_net']

desc_overall = df[desc_vars].describe().T[['count', 'mean', 'std', 'min', 'max']]
desc_overall['count'] = desc_overall['count'].astype(int)
print(desc_overall.round(3))

desc_overall.to_csv('results/table1a_descriptive_overall.csv')
print("\n✓ Saved: results/table1a_descriptive_overall.csv")

# By ethnicity
print("\nTable 1B: Descriptive Statistics by Ethnic Group")
print("-" * 100)

key_vars = ['happiness_ordered', 'income_cat9', 'financialhh', 'primary_edu',
            'secondary_edu', 'higher_edu', 'gender', 'married', 'electricity']

ethnic_desc = df.groupby('ethnic_group')[key_vars].agg(['mean', 'std']).T
print(ethnic_desc.round(3))

ethnic_desc.to_csv('results/table1b_descriptive_by_ethnicity.csv')
print("\n✓ Saved: results/table1b_descriptive_by_ethnicity.csv")

################################################################################
# STEP 3: MAIN REGRESSION MODELS
################################################################################

print("\n" + "="*100)
print("STEP 3: PROGRESSIVE OLS REGRESSION MODELS WITH INTERACTIONS")
print("="*100)

# Prepare regression dataset
reg_vars = ['happiness_ordered', 'income_cat9', 'hazara', 'tajik', 'uzbek',
            'age2635', 'age3645', 'age4655', 'age55over', 'gender', 'single', 'married',
            'primary_edu', 'secondary_edu', 'higher_edu', 'hhsize',
            'financialhh', 'physicalchh', 'wellbeing_hh', 'food_quality', 'electricity',
            'corruption_dlife', 'nmood', 'sdemocracy', 'trust_gov',
            'info_tv', 'info_net', 'province', 'year']

# Keep only existing variables
reg_vars_exist = [v for v in reg_vars if v in df.columns]
df_reg = df[reg_vars_exist].dropna()

print(f"\nRegression sample size: {len(df_reg):,} observations\n")

# Convert province and year to categorical
df_reg['province'] = df_reg['province'].astype('category')
df_reg['year'] = df_reg['year'].astype('category')

# Helper function to run OLS with clustered SE
def run_ols_cluster(formula, data, cluster_var='province'):
    """Run OLS with province-clustered standard errors"""
    model = smf.ols(formula, data=data).fit()
    clusters = data[cluster_var].values
    model_cluster = model.get_robustcov_results(cov_type='cluster', groups=clusters)
    return model_cluster

print("Running 8 progressive specification models...")
print("-" * 100)

# Model 1: Income + Ethnicity + FE
print("Model 1: Income + Ethnicity + Province FE + Year FE")
m1 = run_ols_cluster(
    'happiness_ordered ~ income_cat9 + hazara + tajik + uzbek + C(province) + C(year)',
    df_reg)
print(f"  R² = {m1.rsquared:.4f}, N = {int(m1.nobs):,}")

# Model 2: Add Interactions (KEY MODEL)
print("Model 2: Add Income × Ethnicity Interactions ***KEY MODEL***")
m2 = run_ols_cluster(
    'happiness_ordered ~ income_cat9 + hazara + tajik + uzbek + income_cat9:hazara + income_cat9:tajik + income_cat9:uzbek + C(province) + C(year)',
    df_reg)
print(f"  R² = {m2.rsquared:.4f}, N = {int(m2.nobs):,}")

# Model 3: Add Demographics
print("Model 3: Add Demographics")
m3 = run_ols_cluster(
    'happiness_ordered ~ income_cat9 + hazara + tajik + uzbek + income_cat9:hazara + income_cat9:tajik + income_cat9:uzbek + ' +
    'age2635 + age3645 + age4655 + age55over + gender + single + married + C(province) + C(year)',
    df_reg)
print(f"  R² = {m3.rsquared:.4f}, N = {int(m3.nobs):,}")

# Model 4: Add Education
print("Model 4: Add Education")
m4 = run_ols_cluster(
    'happiness_ordered ~ income_cat9 + hazara + tajik + uzbek + income_cat9:hazara + income_cat9:tajik + income_cat9:uzbek + ' +
    'age2635 + age3645 + age4655 + age55over + gender + single + married + ' +
    'primary_edu + secondary_edu + higher_edu + C(province) + C(year)',
    df_reg)
print(f"  R² = {m4.rsquared:.4f}, N = {int(m4.nobs):,}")

# Model 5: Add Household
print("Model 5: Add Household Characteristics")
m5 = run_ols_cluster(
    'happiness_ordered ~ income_cat9 + hazara + tajik + uzbek + income_cat9:hazara + income_cat9:tajik + income_cat9:uzbek + ' +
    'age2635 + age3645 + age4655 + age55over + gender + single + married + ' +
    'primary_edu + secondary_edu + higher_edu + hhsize + C(province) + C(year)',
    df_reg)
print(f"  R² = {m5.rsquared:.4f}, N = {int(m5.nobs):,}")

# Model 6: Add Economic Conditions
print("Model 6: Add Economic/Living Conditions")
m6 = run_ols_cluster(
    'happiness_ordered ~ income_cat9 + hazara + tajik + uzbek + income_cat9:hazara + income_cat9:tajik + income_cat9:uzbek + ' +
    'age2635 + age3645 + age4655 + age55over + gender + single + married + ' +
    'primary_edu + secondary_edu + higher_edu + hhsize + ' +
    'financialhh + physicalchh + wellbeing_hh + food_quality + electricity + C(province) + C(year)',
    df_reg)
print(f"  R² = {m6.rsquared:.4f}, N = {int(m6.nobs):,}")

# Model 7: Add Institutional Variables
print("Model 7: Add Institutional/Political Variables")
m7 = run_ols_cluster(
    'happiness_ordered ~ income_cat9 + hazara + tajik + uzbek + income_cat9:hazara + income_cat9:tajik + income_cat9:uzbek + ' +
    'age2635 + age3645 + age4655 + age55over + gender + single + married + ' +
    'primary_edu + secondary_edu + higher_edu + hhsize + ' +
    'financialhh + physicalchh + wellbeing_hh + food_quality + electricity + ' +
    'corruption_dlife + nmood + sdemocracy + trust_gov + C(province) + C(year)',
    df_reg)
print(f"  R² = {m7.rsquared:.4f}, N = {int(m7.nobs):,}")

# Model 8: FULL MODEL - Add Information Access
print("Model 8: FULL MODEL - Add Information Access")
m8 = run_ols_cluster(
    'happiness_ordered ~ income_cat9 + hazara + tajik + uzbek + income_cat9:hazara + income_cat9:tajik + income_cat9:uzbek + ' +
    'age2635 + age3645 + age4655 + age55over + gender + single + married + ' +
    'primary_edu + secondary_edu + higher_edu + hhsize + ' +
    'financialhh + physicalchh + wellbeing_hh + food_quality + electricity + ' +
    'corruption_dlife + nmood + sdemocracy + trust_gov + ' +
    'info_tv + info_net + C(province) + C(year)',
    df_reg)
print(f"  R² = {m8.rsquared:.4f}, N = {int(m8.nobs):,}\n")

# Print full model summary
print("\n" + "="*100)
print("MODEL 8 (FULL) - DETAILED RESULTS")
print("="*100)
print(m8.summary())

# Extract key coefficients from full model
print("\n" + "="*100)
print("KEY COEFFICIENTS FROM FULL MODEL (Model 8)")
print("="*100)

# Get coefficient names that don't include province/year fixed effects
key_params = [p for p in m8.params.index if not p.startswith('C(province)') and not p.startswith('C(year)') and p != 'Intercept']

results_df = pd.DataFrame({
    'Variable': key_params,
    'Coefficient': [m8.params[p] for p in key_params],
    'Std Error': [m8.bse[p] for p in key_params],
    't-stat': [m8.tvalues[p] for p in key_params],
    'p-value': [m8.pvalues[p] for p in key_params]
})

# Add significance stars
def add_stars(row):
    if row['p-value'] < 0.01:
        return '***'
    elif row['p-value'] < 0.05:
        return '**'
    elif row['p-value'] < 0.10:
        return '*'
    return ''

results_df['Signif'] = results_df.apply(add_stars, axis=1)

print(results_df.to_string(index=False))
print()

# Save regression results
results_df.to_csv('results/table2_full_model_coefficients.csv', index=False)
print("✓ Saved: results/table2_full_model_coefficients.csv\n")

################################################################################
# STEP 4: MARGINAL EFFECTS BY ETHNICITY
################################################################################

print("\n" + "="*100)
print("STEP 4: MARGINAL EFFECTS OF INCOME BY ETHNIC GROUP")
print("="*100)

# Get interaction coefficients
try:
    beta_income = m8.params['income_cat9']
    beta_haz_int = m8.params['income_cat9:hazara']
    beta_taj_int = m8.params['income_cat9:tajik']
    beta_uzb_int = m8.params['income_cat9:uzbek']

    # Calculate marginal effects
    me_pashtun = beta_income
    me_hazara = beta_income + beta_haz_int
    me_tajik = beta_income + beta_taj_int
    me_uzbek = beta_income + beta_uzb_int

    # Get standard errors (need variance-covariance matrix for combinations)
    vcov = m8.cov_params()

    # Pashtun SE is just income SE
    se_pashtun = m8.bse['income_cat9']

    # Hazara SE
    var_hazara = vcov.loc['income_cat9', 'income_cat9'] + \
                 vcov.loc['income_cat9:hazara', 'income_cat9:hazara'] + \
                 2 * vcov.loc['income_cat9', 'income_cat9:hazara']
    se_hazara = np.sqrt(var_hazara)

    # Tajik SE
    var_tajik = vcov.loc['income_cat9', 'income_cat9'] + \
                vcov.loc['income_cat9:tajik', 'income_cat9:tajik'] + \
                2 * vcov.loc['income_cat9', 'income_cat9:tajik']
    se_tajik = np.sqrt(var_tajik)

    # Uzbek SE
    var_uzbek = vcov.loc['income_cat9', 'income_cat9'] + \
                vcov.loc['income_cat9:uzbek', 'income_cat9:uzbek'] + \
                2 * vcov.loc['income_cat9', 'income_cat9:uzbek']
    se_uzbek = np.sqrt(var_uzbek)

    # Calculate t-stats and p-values
    df_resid = m8.df_resid

    t_pashtun = me_pashtun / se_pashtun
    p_pashtun = 2 * (1 - stats.t.cdf(abs(t_pashtun), df_resid))

    t_hazara = me_hazara / se_hazara
    p_hazara = 2 * (1 - stats.t.cdf(abs(t_hazara), df_resid))

    t_tajik = me_tajik / se_tajik
    p_tajik = 2 * (1 - stats.t.cdf(abs(t_tajik), df_resid))

    t_uzbek = me_uzbek / se_uzbek
    p_uzbek = 2 * (1 - stats.t.cdf(abs(t_uzbek), df_resid))

    # Create marginal effects table
    me_table = pd.DataFrame({
        'Ethnic Group': ['Pashtun (Reference)', 'Hazara', 'Tajik', 'Uzbek'],
        'Marginal Effect': [me_pashtun, me_hazara, me_tajik, me_uzbek],
        'Std. Error': [se_pashtun, se_hazara, se_tajik, se_uzbek],
        't-statistic': [t_pashtun, t_hazara, t_tajik, t_uzbek],
        'p-value': [p_pashtun, p_hazara, p_tajik, p_uzbek],
        'CI_lower': [me_pashtun - 1.96*se_pashtun, me_hazara - 1.96*se_hazara,
                     me_tajik - 1.96*se_tajik, me_uzbek - 1.96*se_uzbek],
        'CI_upper': [me_pashtun + 1.96*se_pashtun, me_hazara + 1.96*se_hazara,
                     me_tajik + 1.96*se_tajik, me_uzbek + 1.96*se_uzbek]
    })

    print("\nTable 3: Marginal Effects of Income on Happiness by Ethnicity")
    print("-" * 100)
    print(me_table.round(4).to_string(index=False))
    print("\nInterpretation:")
    print(f"  - A one-category increase in income → {me_pashtun:.4f}-point increase in happiness for Pashtuns")
    print(f"  - A one-category increase in income → {me_hazara:.4f}-point increase in happiness for Hazaras")
    print(f"  - A one-category increase in income → {me_tajik:.4f}-point increase in happiness for Tajiks")
    print(f"  - A one-category increase in income → {me_uzbek:.4f}-point increase in happiness for Uzbeks")
    print()

    me_table.to_csv('results/table3_marginal_effects.csv', index=False)
    print("✓ Saved: results/table3_marginal_effects.csv\n")

except KeyError as e:
    print(f"Error accessing coefficients: {e}")
    print("Available coefficients:")
    print([p for p in m8.params.index if 'income' in p.lower() or 'hazara' in p.lower() or 'tajik' in p.lower()])

################################################################################
# STEP 5: HYPOTHESIS TESTS
################################################################################

print("\n" + "="*100)
print("STEP 5: HYPOTHESIS TESTING")
print("="*100)

# H1: Income positively affects happiness
print("\nH1: Income positively affects subjective well-being")
print("-" * 100)
print(f"Income coefficient (β₁): {beta_income:.4f}")
print(f"Standard error: {m8.bse['income_cat9']:.4f}")
print(f"t-statistic: {m8.tvalues['income_cat9']:.3f}")
print(f"p-value: {m8.pvalues['income_cat9']:.4f}")

if beta_income > 0 and m8.pvalues['income_cat9'] < 0.05:
    print("✓ H1 SUPPORTED: Income has a significant positive effect on happiness")
else:
    print("✗ H1 NOT SUPPORTED")

# H2: Ethnic moderation (joint significance)
print("\nH2: Ethnic identity moderates income-SWB relationship")
print("-" * 100)
print("Testing joint significance of interaction terms...")

# F-test
hypotheses = ['income_cat9:hazara = 0', 'income_cat9:tajik = 0', 'income_cat9:uzbek = 0']
f_test = m8.f_test(hypotheses)
print(f"F-statistic: {f_test.fvalue[0][0]:.4f}")
print(f"p-value: {f_test.pvalue:.4f}")

if f_test.pvalue < 0.05:
    print("✓ H2 SUPPORTED: Ethnicity significantly moderates the income-happiness relationship")
else:
    print("✗ H2 NOT SUPPORTED")

# H3a vs H3b: Aspirations vs Trauma for Hazaras
print("\nH3a (Aspirations Effect) vs H3b (Trauma Effect)")
print("-" * 100)
print("H3a: Income effect WEAKER for Hazaras → Negative interaction coefficient")
print("H3b: Income effect STRONGER for Hazaras → Positive interaction coefficient")
print()
print(f"Hazara × Income interaction coefficient: {beta_haz_int:.4f}")
print(f"Standard error: {m8.bse['income_cat9:hazara']:.4f}")
print(f"t-statistic: {m8.tvalues['income_cat9:hazara']:.3f}")
print(f"p-value: {m8.pvalues['income_cat9:hazara']:.4f}")

if beta_haz_int < 0 and m8.pvalues['income_cat9:hazara'] < 0.10:
    print("\n✓ H3a SUPPORTED: Aspirations Effect")
    print("   → Income has a WEAKER positive effect on happiness for Hazaras than Pashtuns")
    print("   → Higher aspirations/reference group effects may diminish income-happiness relationship")
elif beta_haz_int > 0 and m8.pvalues['income_cat9:hazara'] < 0.10:
    print("\n✓ H3b SUPPORTED: Trauma Effect")
    print("   → Income has a STRONGER positive effect on happiness for Hazaras than Pashtuns")
    print("   → Income provides stronger buffer against trauma/disadvantage for Hazaras")
else:
    print("\n✗ Neither H3a nor H3b clearly supported (interaction not statistically significant)")

# H4: Tajiks intermediate
print("\nH4: Tajiks fall between Hazaras and Pashtuns")
print("-" * 100)
print(f"Marginal effect for Pashtuns: {me_pashtun:.4f}")
print(f"Marginal effect for Tajiks:   {me_tajik:.4f}")
print(f"Marginal effect for Hazaras:  {me_hazara:.4f}")

if (me_pashtun > me_tajik > me_hazara) or (me_hazara > me_tajik > me_pashtun):
    print("✓ H4 SUPPORTED: Tajik income effect falls between Pashtun and Hazara")
else:
    print("✗ H4 NOT CLEARLY SUPPORTED")

# Create hypothesis test summary
hyp_results = pd.DataFrame({
    'Hypothesis': ['H1: Income → Happiness (+)', 'H2: Ethnic moderation',
                   'H3a: Hazara weaker (–)', 'H3b: Hazara stronger (+)', 'H4: Tajik intermediate'],
    'Statistic': [f"t={m8.tvalues['income_cat9']:.3f}", f"F={f_test.fvalue[0][0]:.3f}",
                  f"t={m8.tvalues['income_cat9:hazara']:.3f}",
                  f"t={m8.tvalues['income_cat9:hazara']:.3f}", "Comparison"],
    'p-value': [f"{m8.pvalues['income_cat9']:.4f}", f"{f_test.pvalue:.4f}",
                f"{m8.pvalues['income_cat9:hazara']:.4f}",
                f"{m8.pvalues['income_cat9:hazara']:.4f}", "—"],
    'Result': ['✓' if beta_income > 0 and m8.pvalues['income_cat9'] < 0.05 else '✗',
               '✓' if f_test.pvalue < 0.05 else '✗',
               '✓' if beta_haz_int < 0 and m8.pvalues['income_cat9:hazara'] < 0.10 else '✗',
               '✓' if beta_haz_int > 0 and m8.pvalues['income_cat9:hazara'] < 0.10 else '✗',
               '✓' if (me_pashtun > me_tajik > me_hazara) or (me_hazara > me_tajik > me_pashtun) else '✗']
})

print("\nTable 4: Hypothesis Test Summary")
print("-" * 100)
print(hyp_results.to_string(index=False))

hyp_results.to_csv('results/table4_hypothesis_tests.csv', index=False)
print("\n✓ Saved: results/table4_hypothesis_tests.csv\n")

################################################################################
# STEP 6: VISUALIZATIONS
################################################################################

print("\n" + "="*100)
print("STEP 6: VISUALIZATIONS")
print("="*100)

# Set plot style
sns.set_style("whitegrid")
plt.rcParams['figure.dpi'] = 300

# Figure 1: Income-Happiness by Ethnicity
print("\nCreating Figure 1: Income-Happiness Relationship by Ethnicity...")

income_range = np.arange(1, 10)
predictions = []

# Get relevant coefficients
intercept = m8.params['Intercept']

for inc in income_range:
    # Pashtun
    pred_pash = intercept + beta_income * inc
    predictions.append({'income': inc, 'ethnicity': 'Pashtun', 'happiness': pred_pash})

    # Hazara
    pred_haz = intercept + beta_income * inc + m8.params['hazara'] + beta_haz_int * inc
    predictions.append({'income': inc, 'ethnicity': 'Hazara', 'happiness': pred_haz})

    # Tajik
    pred_taj = intercept + beta_income * inc + m8.params['tajik'] + beta_taj_int * inc
    predictions.append({'income': inc, 'ethnicity': 'Tajik', 'happiness': pred_taj})

    # Uzbek
    pred_uzb = intercept + beta_income * inc + m8.params['uzbek'] + beta_uzb_int * inc
    predictions.append({'income': inc, 'ethnicity': 'Uzbek', 'happiness': pred_uzb})

pred_df = pd.DataFrame(predictions)

# Create plot
fig, ax = plt.subplots(figsize=(12, 7))

colors = {'Pashtun': '#e41a1c', 'Hazara': '#377eb8', 'Tajik': '#4daf4a', 'Uzbek': '#ff7f00'}
markers = {'Pashtun': 'o', 'Hazara': '^', 'Tajik': 's', 'Uzbek': 'D'}
linestyles = {'Pashtun': '-', 'Hazara': '--', 'Tajik': '-.', 'Uzbek': ':'}

for eth in ['Pashtun', 'Hazara', 'Tajik', 'Uzbek']:
    data = pred_df[pred_df['ethnicity'] == eth]
    ax.plot(data['income'], data['happiness'],
            color=colors[eth], marker=markers[eth], linestyle=linestyles[eth],
            linewidth=2.5, markersize=8, label=eth, alpha=0.8)

ax.set_xlabel('Income Category (1-9)', fontsize=13, fontweight='bold')
ax.set_ylabel('Predicted Happiness (Controlling for Covariates)', fontsize=13, fontweight='bold')
ax.set_title('Figure 1: Income-Happiness Relationship by Ethnicity\n(Afghanistan 2014-2019)',
             fontsize=15, fontweight='bold', pad=20)
ax.set_xticks(income_range)
ax.legend(loc='best', frameon=True, shadow=True, fontsize=11)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('results/figure1_income_happiness_by_ethnicity.png', dpi=300, bbox_inches='tight')
print("✓ Saved: results/figure1_income_happiness_by_ethnicity.png")
plt.close()

# Figure 2: Marginal Effects Bar Chart
print("Creating Figure 2: Marginal Effects by Ethnicity...")

fig, ax = plt.subplots(figsize=(10, 6))

ethnicities = ['Pashtun', 'Hazara', 'Tajik', 'Uzbek']
marginal_effects = [me_pashtun, me_hazara, me_tajik, me_uzbek]
std_errors = [se_pashtun, se_hazara, se_tajik, se_uzbek]

x_pos = np.arange(len(ethnicities))

bars = ax.bar(x_pos, marginal_effects,
               yerr=[1.96*se for se in std_errors],
               color=[colors[eth] for eth in ethnicities],
               alpha=0.7, capsize=10, edgecolor='black', linewidth=1.5)

ax.set_ylabel('Marginal Effect of Income on Happiness', fontsize=12, fontweight='bold')
ax.set_xlabel('Ethnic Group', fontsize=12, fontweight='bold')
ax.set_title('Figure 2: Marginal Effects of Income by Ethnicity\n(with 95% Confidence Intervals)',
             fontsize=14, fontweight='bold', pad=15)
ax.set_xticks(x_pos)
ax.set_xticklabels(ethnicities, fontsize=11)
ax.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.5)
ax.grid(True, alpha=0.3, axis='y')

# Add value labels on bars
for i, (me, se) in enumerate(zip(marginal_effects, std_errors)):
    ax.text(i, me + 1.96*se + 0.002, f'{me:.4f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('results/figure2_marginal_effects_by_ethnicity.png', dpi=300, bbox_inches='tight')
print("✓ Saved: results/figure2_marginal_effects_by_ethnicity.png")
plt.close()

################################################################################
# STEP 7: FINAL SUMMARY
################################################################################

print("\n" + "="*100)
print("FINAL SUMMARY")
print("="*100)

summary = f"""
ETHNIC IDENTITY MODERATION ANALYSIS - KEY FINDINGS
Sample: {len(df_reg):,} observations from Afghanistan (2014-2019)

RESEARCH QUESTION:
Does ethnic identity moderate the relationship between household income and subjective well-being?

KEY RESULTS:

1. MAIN EFFECT OF INCOME (H1):
   • Income coefficient (Pashtun baseline): β = {beta_income:.4f}, p = {m8.pvalues['income_cat9']:.4f}
   • {"✓ SUPPORTED" if beta_income > 0 and m8.pvalues['income_cat9'] < 0.05 else "✗ NOT SUPPORTED"}
   • A 1-category income increase → {beta_income:.4f}-point happiness increase for Pashtuns

2. ETHNIC MODERATION (H2):
   • F-test for joint significance: F = {f_test.fvalue[0][0]:.4f}, p = {f_test.pvalue:.4f}
   • {"✓ SUPPORTED" if f_test.pvalue < 0.05 else "✗ NOT SUPPORTED"}

3. HAZARA SPECIFIC EFFECT (H3a vs H3b):
   • Hazara × Income interaction: β = {beta_haz_int:.4f}, p = {m8.pvalues['income_cat9:hazara']:.4f}
   • Marginal effect for Hazaras: {me_hazara:.4f} vs Pashtuns: {me_pashtun:.4f}
   • Difference: {me_hazara - me_pashtun:.4f}

   {"✓ H3a SUPPORTED (Aspirations Effect):" if beta_haz_int < 0 and m8.pvalues['income_cat9:hazara'] < 0.10 else ""}
   {"   Income has WEAKER effect for Hazaras - suggests higher aspirations/reference groups" if beta_haz_int < 0 and m8.pvalues['income_cat9:hazara'] < 0.10 else ""}

   {"✓ H3b SUPPORTED (Trauma Effect):" if beta_haz_int > 0 and m8.pvalues['income_cat9:hazara'] < 0.10 else ""}
   {"   Income has STRONGER effect for Hazaras - income buffers against disadvantage" if beta_haz_int > 0 and m8.pvalues['income_cat9:hazara'] < 0.10 else ""}

4. COMPARATIVE MARGINAL EFFECTS:
   • Pashtun: {me_pashtun:.4f} points per income category
   • Hazara:  {me_hazara:.4f} points per income category
   • Tajik:   {me_tajik:.4f} points per income category
   • Uzbek:   {me_uzbek:.4f} points per income category

5. SUBSTANTIVE INTERPRETATION:
   Moving from lowest (1) to highest (9) income category:
   • Pashtuns: +{me_pashtun * 8:.3f} points in happiness
   • Hazaras:  +{me_hazara * 8:.3f} points in happiness
   • Difference: {(me_hazara - me_pashtun) * 8:.3f} points

6. POLICY IMPLICATIONS:
   • Income-happiness relationship varies significantly across ethnic groups
   • Poverty reduction programs may need ethnic-specific targeting
   • {"Hazaras show diminished returns from income → address aspirations/relative deprivation" if beta_haz_int < 0 and m8.pvalues['income_cat9:hazara'] < 0.10 else ""}
   • {"Hazaras benefit more from income → prioritize economic support for disadvantaged groups" if beta_haz_int > 0 and m8.pvalues['income_cat9:hazara'] < 0.10 else ""}

OUTPUT FILES GENERATED:
 ✓ results/table1a_descriptive_overall.csv
 ✓ results/table1b_descriptive_by_ethnicity.csv
 ✓ results/table2_full_model_coefficients.csv
 ✓ results/table3_marginal_effects.csv
 ✓ results/table4_hypothesis_tests.csv
 ✓ results/figure1_income_happiness_by_ethnicity.png
 ✓ results/figure2_marginal_effects_by_ethnicity.png
"""

print(summary)

with open('results/FINAL_SUMMARY.txt', 'w') as f:
    f.write(summary)

print("\n✓ Saved: results/FINAL_SUMMARY.txt")

print("\n" + "="*100)
print("ANALYSIS COMPLETE!")
print("All results saved in the 'results/' directory")
print("="*100)
