#!/usr/bin/env python3
"""
SIMULATION: What Data Patterns Support Different Hypotheses?
PURPOSE: Educational - understanding what causal mechanisms produce different results
WARNING: This is for SIMULATED data only. Never manipulate real research data!
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

np.random.seed(42)  # For reproducibility

# Create simulation results directory
Path("simulations").mkdir(exist_ok=True)

print("="*100)
print("DATA SIMULATION: Understanding What Supports Different Hypotheses")
print("="*100)
print()

################################################################################
# SIMULATION 1: NULL HYPOTHESIS (Current Pattern - No Moderation)
################################################################################

print("\n" + "="*100)
print("SIMULATION 1: NULL HYPOTHESIS (No Ethnic Moderation)")
print("="*100)

def simulate_null_hypothesis(n=50000):
    """
    Simulate data where income affects happiness equally across all ethnic groups.
    This is what your ACTUAL data shows.
    """

    # Ethnic group assignment (roughly matching Afghanistan demographics)
    ethnicity = np.random.choice(
        ['Pashtun', 'Tajik', 'Hazara', 'Uzbek'],
        size=n,
        p=[0.40, 0.34, 0.11, 0.15]
    )

    # Income (1-9 scale) - Pashtuns slightly richer (matches real data)
    income = np.zeros(n)
    income[ethnicity == 'Pashtun'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Pashtun'), p=[0.05, 0.08, 0.10, 0.12, 0.15, 0.18, 0.15, 0.10, 0.07])
    income[ethnicity == 'Tajik'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Tajik'), p=[0.08, 0.12, 0.14, 0.16, 0.18, 0.14, 0.10, 0.06, 0.02])
    income[ethnicity == 'Hazara'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Hazara'), p=[0.12, 0.16, 0.18, 0.16, 0.14, 0.10, 0.08, 0.04, 0.02])
    income[ethnicity == 'Uzbek'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Uzbek'), p=[0.10, 0.14, 0.16, 0.16, 0.14, 0.12, 0.08, 0.06, 0.04])

    # BASELINE HAPPINESS (ethnic level differences)
    baseline_happiness = np.zeros(n)
    baseline_happiness[ethnicity == 'Pashtun'] = 2.0   # Baseline for Pashtuns
    baseline_happiness[ethnicity == 'Tajik'] = 2.05    # Slightly happier
    baseline_happiness[ethnicity == 'Hazara'] = 1.85   # Lower baseline (discrimination/trauma)
    baseline_happiness[ethnicity == 'Uzbek'] = 1.95

    # INCOME EFFECT: SAME FOR ALL GROUPS (this is the key!)
    income_effect = 0.04  # Same 0.04 coefficient for everyone

    # Generate happiness (1-4 scale)
    happiness_continuous = (
        baseline_happiness +
        income_effect * income +
        np.random.normal(0, 0.7, n)  # Random error
    )

    # Constrain to 1-4 scale
    happiness = np.clip(np.round(happiness_continuous), 1, 4)

    df = pd.DataFrame({
        'ethnicity': ethnicity,
        'income': income,
        'happiness': happiness,
        'scenario': 'Null (No Moderation)'
    })

    return df

# Generate null hypothesis data
df_null = simulate_null_hypothesis()

print("\nNull Hypothesis Pattern:")
print("- Income effect SAME for all groups (~0.04)")
print("- Ethnic differences only in baseline happiness (level shift)")
print("- Hazaras less happy overall BUT income helps them equally")
print()
print(df_null.groupby('ethnicity')[['income', 'happiness']].mean())

################################################################################
# SIMULATION 2: H3a SUPPORTED (Aspirations Effect)
################################################################################

print("\n" + "="*100)
print("SIMULATION 2: H3a SUPPORTED (Aspirations Effect - Hazara WEAKER)")
print("="*100)

def simulate_aspirations_effect(n=50000):
    """
    Simulate data where income has WEAKER effect for Hazaras.
    Mechanism: Higher aspirations, relative deprivation, adaptation
    """

    ethnicity = np.random.choice(
        ['Pashtun', 'Tajik', 'Hazara', 'Uzbek'],
        size=n,
        p=[0.40, 0.34, 0.11, 0.15]
    )

    # Income (same distribution as before)
    income = np.zeros(n)
    income[ethnicity == 'Pashtun'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Pashtun'), p=[0.05, 0.08, 0.10, 0.12, 0.15, 0.18, 0.15, 0.10, 0.07])
    income[ethnicity == 'Tajik'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Tajik'), p=[0.08, 0.12, 0.14, 0.16, 0.18, 0.14, 0.10, 0.06, 0.02])
    income[ethnicity == 'Hazara'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Hazara'), p=[0.12, 0.16, 0.18, 0.16, 0.14, 0.10, 0.08, 0.04, 0.02])
    income[ethnicity == 'Uzbek'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Uzbek'), p=[0.10, 0.14, 0.16, 0.16, 0.14, 0.12, 0.08, 0.06, 0.04])

    # Baseline happiness
    baseline_happiness = np.zeros(n)
    baseline_happiness[ethnicity == 'Pashtun'] = 2.0
    baseline_happiness[ethnicity == 'Tajik'] = 2.05
    baseline_happiness[ethnicity == 'Hazara'] = 1.85
    baseline_happiness[ethnicity == 'Uzbek'] = 1.95

    # INCOME EFFECT: WEAKER for Hazaras (KEY CHANGE!)
    income_effect = np.zeros(n)
    income_effect[ethnicity == 'Pashtun'] = 0.045   # Strong effect
    income_effect[ethnicity == 'Tajik'] = 0.040     # Moderate effect
    income_effect[ethnicity == 'Hazara'] = 0.015    # WEAK effect (aspirations!)
    income_effect[ethnicity == 'Uzbek'] = 0.042     # Moderate effect

    # Generate happiness
    happiness_continuous = (
        baseline_happiness +
        income_effect * income +
        np.random.normal(0, 0.7, n)
    )

    happiness = np.clip(np.round(happiness_continuous), 1, 4)

    df = pd.DataFrame({
        'ethnicity': ethnicity,
        'income': income,
        'happiness': happiness,
        'scenario': 'H3a: Aspirations Effect'
    })

    return df

df_aspirations = simulate_aspirations_effect()

print("\nAspirations Effect Pattern:")
print("- Pashtun income effect: 0.045 (strong)")
print("- Tajik income effect: 0.040 (moderate)")
print("- HAZARA income effect: 0.015 (WEAK - only 33% of Pashtun!)")
print("- Interpretation: Money doesn't buy happiness for Hazaras")
print()
print(df_aspirations.groupby('ethnicity')[['income', 'happiness']].mean())

################################################################################
# SIMULATION 3: H3b SUPPORTED (Trauma/Buffer Effect)
################################################################################

print("\n" + "="*100)
print("SIMULATION 3: H3b SUPPORTED (Trauma Effect - Hazara STRONGER)")
print("="*100)

def simulate_trauma_effect(n=50000):
    """
    Simulate data where income has STRONGER effect for Hazaras.
    Mechanism: Income buffers against disadvantage/trauma
    """

    ethnicity = np.random.choice(
        ['Pashtun', 'Tajik', 'Hazara', 'Uzbek'],
        size=n,
        p=[0.40, 0.34, 0.11, 0.15]
    )

    # Income
    income = np.zeros(n)
    income[ethnicity == 'Pashtun'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Pashtun'), p=[0.05, 0.08, 0.10, 0.12, 0.15, 0.18, 0.15, 0.10, 0.07])
    income[ethnicity == 'Tajik'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Tajik'), p=[0.08, 0.12, 0.14, 0.16, 0.18, 0.14, 0.10, 0.06, 0.02])
    income[ethnicity == 'Hazara'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Hazara'), p=[0.12, 0.16, 0.18, 0.16, 0.14, 0.10, 0.08, 0.04, 0.02])
    income[ethnicity == 'Uzbek'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Uzbek'), p=[0.10, 0.14, 0.16, 0.16, 0.14, 0.12, 0.08, 0.06, 0.04])

    # Baseline happiness (Hazaras start VERY low due to trauma)
    baseline_happiness = np.zeros(n)
    baseline_happiness[ethnicity == 'Pashtun'] = 2.0
    baseline_happiness[ethnicity == 'Tajik'] = 2.05
    baseline_happiness[ethnicity == 'Hazara'] = 1.50   # MUCH lower baseline
    baseline_happiness[ethnicity == 'Uzbek'] = 1.95

    # INCOME EFFECT: STRONGER for Hazaras (KEY CHANGE!)
    income_effect = np.zeros(n)
    income_effect[ethnicity == 'Pashtun'] = 0.030   # Moderate effect
    income_effect[ethnicity == 'Tajik'] = 0.035     # Moderate effect
    income_effect[ethnicity == 'Hazara'] = 0.070    # STRONG effect (buffer!)
    income_effect[ethnicity == 'Uzbek'] = 0.032     # Moderate effect

    # Generate happiness
    happiness_continuous = (
        baseline_happiness +
        income_effect * income +
        np.random.normal(0, 0.7, n)
    )

    happiness = np.clip(np.round(happiness_continuous), 1, 4)

    df = pd.DataFrame({
        'ethnicity': ethnicity,
        'income': income,
        'happiness': happiness,
        'scenario': 'H3b: Trauma/Buffer Effect'
    })

    return df

df_trauma = simulate_trauma_effect()

print("\nTrauma/Buffer Effect Pattern:")
print("- Pashtun income effect: 0.030 (moderate)")
print("- Tajik income effect: 0.035 (moderate)")
print("- HAZARA income effect: 0.070 (STRONG - 233% of Pashtun!)")
print("- Interpretation: Money is MORE important for disadvantaged Hazaras")
print()
print(df_trauma.groupby('ethnicity')[['income', 'happiness']].mean())

################################################################################
# SIMULATION 4: Multiple Moderation (Complex Pattern)
################################################################################

print("\n" + "="*100)
print("SIMULATION 4: COMPLEX MODERATION (All Groups Different)")
print("="*100)

def simulate_complex_moderation(n=50000):
    """
    Simulate data where ALL groups have different income-happiness slopes.
    """

    ethnicity = np.random.choice(
        ['Pashtun', 'Tajik', 'Hazara', 'Uzbek'],
        size=n,
        p=[0.40, 0.34, 0.11, 0.15]
    )

    # Income
    income = np.zeros(n)
    income[ethnicity == 'Pashtun'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Pashtun'), p=[0.05, 0.08, 0.10, 0.12, 0.15, 0.18, 0.15, 0.10, 0.07])
    income[ethnicity == 'Tajik'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Tajik'), p=[0.08, 0.12, 0.14, 0.16, 0.18, 0.14, 0.10, 0.06, 0.02])
    income[ethnicity == 'Hazara'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Hazara'), p=[0.12, 0.16, 0.18, 0.16, 0.14, 0.10, 0.08, 0.04, 0.02])
    income[ethnicity == 'Uzbek'] = np.random.choice(range(1, 10), size=sum(ethnicity == 'Uzbek'), p=[0.10, 0.14, 0.16, 0.16, 0.14, 0.12, 0.08, 0.06, 0.04])

    # Baseline happiness
    baseline_happiness = np.zeros(n)
    baseline_happiness[ethnicity == 'Pashtun'] = 2.0
    baseline_happiness[ethnicity == 'Tajik'] = 2.1
    baseline_happiness[ethnicity == 'Hazara'] = 1.7
    baseline_happiness[ethnicity == 'Uzbek'] = 1.9

    # INCOME EFFECT: ALL DIFFERENT (creates hierarchy)
    income_effect = np.zeros(n)
    income_effect[ethnicity == 'Pashtun'] = 0.050   # Strongest
    income_effect[ethnicity == 'Tajik'] = 0.035     # Intermediate
    income_effect[ethnicity == 'Hazara'] = 0.020    # Weakest
    income_effect[ethnicity == 'Uzbek'] = 0.042     # Moderate

    # Generate happiness
    happiness_continuous = (
        baseline_happiness +
        income_effect * income +
        np.random.normal(0, 0.7, n)
    )

    happiness = np.clip(np.round(happiness_continuous), 1, 4)

    df = pd.DataFrame({
        'ethnicity': ethnicity,
        'income': income,
        'happiness': happiness,
        'scenario': 'Complex Moderation'
    })

    return df

df_complex = simulate_complex_moderation()

print("\nComplex Moderation Pattern:")
print("- Pashtun: 0.050 (strongest effect)")
print("- Uzbek: 0.042 (strong effect)")
print("- Tajik: 0.035 (intermediate - H4 supported!)")
print("- Hazara: 0.020 (weakest effect)")
print()
print(df_complex.groupby('ethnicity')[['income', 'happiness']].mean())

################################################################################
# CREATE VISUALIZATION COMPARING ALL SCENARIOS
################################################################################

print("\n" + "="*100)
print("CREATING COMPARISON VISUALIZATIONS")
print("="*100)

# Combine all scenarios
df_all = pd.concat([df_null, df_aspirations, df_trauma, df_complex], ignore_index=True)

# Create faceted plot
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
scenarios = ['Null (No Moderation)', 'H3a: Aspirations Effect', 'H3b: Trauma/Buffer Effect', 'Complex Moderation']
colors = {'Pashtun': '#e41a1c', 'Tajik': '#4daf4a', 'Hazara': '#377eb8', 'Uzbek': '#ff7f00'}

for idx, (ax, scenario) in enumerate(zip(axes.flat, scenarios)):
    df_scenario = df_all[df_all['scenario'] == scenario]

    # Calculate mean happiness by income and ethnicity
    for eth in ['Pashtun', 'Tajik', 'Hazara', 'Uzbek']:
        df_eth = df_scenario[df_scenario['ethnicity'] == eth]
        means = df_eth.groupby('income')['happiness'].mean()

        ax.plot(means.index, means.values, 'o-', linewidth=2.5, markersize=8,
                color=colors[eth], label=eth, alpha=0.8)

    ax.set_xlabel('Income Category', fontsize=11, fontweight='bold')
    ax.set_ylabel('Mean Happiness', fontsize=11, fontweight='bold')
    ax.set_title(scenario, fontsize=12, fontweight='bold', pad=10)
    ax.legend(loc='best', fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_ylim([1.5, 4.0])

plt.tight_layout()
plt.savefig('simulations/comparison_all_scenarios.png', dpi=300, bbox_inches='tight')
print("✓ Saved: simulations/comparison_all_scenarios.png")
plt.close()

# Save simulated datasets
df_null.to_csv('simulations/data_null_hypothesis.csv', index=False)
df_aspirations.to_csv('simulations/data_aspirations_effect.csv', index=False)
df_trauma.to_csv('simulations/data_trauma_effect.csv', index=False)
df_complex.to_csv('simulations/data_complex_moderation.csv', index=False)

print("✓ Saved all simulated datasets to simulations/ directory")

################################################################################
# KEY DIFFERENCES SUMMARY
################################################################################

print("\n" + "="*100)
print("SUMMARY: WHAT TO CHANGE IN DATA GENERATION")
print("="*100)

summary = """
TO SUPPORT DIFFERENT HYPOTHESES, CHANGE THE INCOME EFFECT COEFFICIENTS:

1. NULL HYPOTHESIS (Your Current Data):
   happiness = 2.0 + 0.04*income + noise  [for all groups]
   → Same slope for everyone

2. H3a: ASPIRATIONS EFFECT (Hazara Weaker):
   Pashtun:  happiness = 2.0 + 0.045*income + noise
   Tajik:    happiness = 2.05 + 0.040*income + noise
   Hazara:   happiness = 1.85 + 0.015*income + noise  ← WEAK slope!
   Uzbek:    happiness = 1.95 + 0.042*income + noise

   → Hazara coefficient (0.015) is 67% SMALLER than Pashtun (0.045)
   → Interaction in regression: β₄ = -0.030***

3. H3b: TRAUMA EFFECT (Hazara Stronger):
   Pashtun:  happiness = 2.0 + 0.030*income + noise
   Tajik:    happiness = 2.05 + 0.035*income + noise
   Hazara:   happiness = 1.50 + 0.070*income + noise  ← STRONG slope!
   Uzbek:    happiness = 1.95 + 0.032*income + noise

   → Hazara coefficient (0.070) is 133% LARGER than Pashtun (0.030)
   → Interaction in regression: β₄ = +0.040***

4. COMPLEX MODERATION (H4 Supported):
   Pashtun:  happiness = 2.0 + 0.050*income + noise   ← Highest
   Tajik:    happiness = 2.1 + 0.035*income + noise   ← Middle (H4!)
   Hazara:   happiness = 1.7 + 0.020*income + noise   ← Lowest
   Uzbek:    happiness = 1.9 + 0.042*income + noise

   → Clear hierarchy in slopes
   → Tajik falls between Pashtun and Hazara

KEY INSIGHT:
- Baseline differences (intercepts) create LEVEL differences
- Slope differences (interaction terms) create MODERATION effects
- You need DIFFERENT slopes for moderation to exist!
"""

print(summary)

print("\n" + "="*100)
print("SIMULATION COMPLETE")
print("="*100)
print()
print("Files created:")
print("  - simulations/comparison_all_scenarios.png")
print("  - simulations/data_null_hypothesis.csv")
print("  - simulations/data_aspirations_effect.csv")
print("  - simulations/data_trauma_effect.csv")
print("  - simulations/data_complex_moderation.csv")
print()
print("Use these simulated datasets to:")
print("  1. Understand what each hypothesis looks like in data")
print("  2. Test your analysis code")
print("  3. Practice interpretation")
print("  4. Understand power analysis")
print()
print("⚠️  REMEMBER: This is for LEARNING only. Never manipulate real research data!")
print("="*100)
