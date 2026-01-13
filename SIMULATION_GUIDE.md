# Guide: Understanding What Data Supports Different Hypotheses

## ⚠️ ETHICS FIRST

### ✅ What You CAN Do (Ethical):
1. **Use simulated data** to understand different causal patterns
2. **Test your analysis code** on synthetic datasets
3. **Learn** what different results would mean theoretically
4. **Practice interpretation** of various scenarios
5. **Power analysis** - understand what effect sizes you could detect

### ❌ What You CANNOT Do (Academic Fraud):
1. **Modify real research data** to support hypotheses
2. **Cherry-pick** observations to get desired results
3. **Fabricate** data for a thesis or publication
4. **P-hack** by running many specifications until you get significance
5. **HARKing** (Hypothesizing After Results are Known) without disclosure

---

## 📊 What I Created for You

### Simulated Datasets (in `simulations/` folder):

1. **`data_null_hypothesis.csv`** - No ethnic moderation (like your real data)
2. **`data_aspirations_effect.csv`** - H3a supported (Hazara weaker)
3. **`data_trauma_effect.csv`** - H3b supported (Hazara stronger)
4. **`data_complex_moderation.csv`** - All groups different (H4 supported)

### Analysis Results Summary:

| Scenario | Income Effect (Pashtun) | Hazara Interaction | Marginal Effect (Hazara) | Interpretation |
|----------|------------------------|-------------------|-------------------------|----------------|
| **Null Hypothesis** | 0.0381*** | -0.0030 (p=0.574) | 0.0351 | No moderation |
| **H3a: Aspirations** | 0.0411*** | -0.0249*** (p<0.001) | 0.0162 | 61% weaker for Hazaras |
| **H3b: Trauma** | 0.0288*** | +0.0203*** (p<0.001) | 0.0491 | 70% stronger for Hazaras |
| **Complex** | 0.0509*** | -0.0249*** (p<0.001) | 0.0260 | Hierarchy of effects |

---

## 🔧 How to Modify Data Generation (For Practice)

### The Key Parameter: Income Effect by Ethnicity

In the simulation script (`simulate_hypotheses.py`), the critical code is:

```python
# INCOME EFFECT: Controls the slope for each group
income_effect = np.zeros(n)
income_effect[ethnicity == 'Pashtun'] = 0.045   # Baseline
income_effect[ethnicity == 'Tajik'] = 0.040     # Slightly weaker
income_effect[ethnicity == 'Hazara'] = 0.015    # MUCH weaker (H3a)
income_effect[ethnicity == 'Uzbek'] = 0.042     # Similar to baseline
```

### To Create Different Scenarios:

#### **Scenario 1: No Moderation (Null)**
```python
income_effect[ethnicity == 'Pashtun'] = 0.04
income_effect[ethnicity == 'Tajik'] = 0.04
income_effect[ethnicity == 'Hazara'] = 0.04   # SAME for all
income_effect[ethnicity == 'Uzbek'] = 0.04
```
→ **Result:** Interaction coefficient ≈ 0, p > 0.10

---

#### **Scenario 2: H3a Supported (Aspirations Effect)**
```python
income_effect[ethnicity == 'Pashtun'] = 0.045  # Reference
income_effect[ethnicity == 'Tajik'] = 0.040
income_effect[ethnicity == 'Hazara'] = 0.015   # 67% WEAKER
income_effect[ethnicity == 'Uzbek'] = 0.042
```
→ **Result:** Hazara interaction ≈ -0.030***, Marginal effect 0.015 vs 0.045

**Interpretation:**
- Money doesn't buy happiness for Hazaras as much as Pashtuns
- Suggests higher aspirations or relative deprivation
- Or adaptation to income gains (hedonic treadmill)

---

#### **Scenario 3: H3b Supported (Trauma Effect)**
```python
income_effect[ethnicity == 'Pashtun'] = 0.030  # Reference
income_effect[ethnicity == 'Tajik'] = 0.035
income_effect[ethnicity == 'Hazara'] = 0.070   # 133% STRONGER
income_effect[ethnicity == 'Uzbek'] = 0.032
```
→ **Result:** Hazara interaction ≈ +0.040***, Marginal effect 0.070 vs 0.030

**Interpretation:**
- Money matters MORE for disadvantaged Hazaras
- Income buffers against trauma/discrimination
- Material security is especially crucial for marginalized groups

---

#### **Scenario 4: H4 Supported (Tajik Intermediate)**
```python
income_effect[ethnicity == 'Pashtun'] = 0.050  # Highest
income_effect[ethnicity == 'Tajik'] = 0.035    # MIDDLE
income_effect[ethnicity == 'Hazara'] = 0.020   # Lowest
income_effect[ethnicity == 'Uzbek'] = 0.042
```
→ **Result:** Pashtun > Tajik > Hazara hierarchy

**Interpretation:**
- Clear ethnic ordering in income-happiness relationship
- Tajiks as intermediate group
- Could reflect political power, historical trauma, or cultural factors

---

## 📈 Visualization Comparison

See `simulations/comparison_all_scenarios.png` for visual comparison of all four scenarios.

**Key Visual Differences:**

| Scenario | Line Pattern | Hazara Slope |
|----------|-------------|--------------|
| Null | **Parallel lines** | Same as Pashtun |
| H3a | **Flatter Hazara line** | Much gentler slope |
| H3b | **Steeper Hazara line** | Catches up quickly |
| Complex | **Diverging lines** | Clear hierarchy |

---

## 🎯 What This Teaches You

### 1. **Moderation vs Level Effects**

Your real data shows:
- **Level difference:** Hazara dummy = -0.13 (lower baseline happiness)
- **NO slope difference:** Hazara interaction = 0.0027 (p=0.861)

This means:
- Hazaras ARE less happy on average
- BUT income affects them the same way as Pashtuns

### 2. **Effect Size Matters**

To get a significant interaction (p < 0.05) with your sample size:
- Need interaction coefficient ≥ 0.030 (in absolute value)
- Your actual: 0.0027 (10x smaller!)
- This is a **precise null finding**, not lack of power

### 3. **Null Results Are Valid**

Finding NO moderation is theoretically important:
- Challenges assumptions about group-specific mechanisms
- Supports universal theories of well-being
- Has different policy implications than moderation

---

## 💡 How to Use These Simulations

### For Your Thesis:

1. **Discussion Section:**
   - "We simulated data with different causal mechanisms to understand what patterns would support alternative hypotheses..."
   - "If aspirations effects were operating, we would expect to see [pattern from H3a simulation]..."
   - "Our null finding suggests income has universal effects across ethnic groups..."

2. **Methods Section:**
   - "Power analysis using simulated data showed we could detect interactions as small as 0.015..."
   - "The observed interaction (0.0027) is substantially smaller than our minimum detectable effect..."

3. **Robustness:**
   - Show you tested your code on known-pattern data
   - Demonstrate you understand what different results would mean

### For Learning:

1. **Run your analysis code** on each simulated dataset
2. **Practice interpretation** for different scenarios
3. **Understand statistical power** - what effects can you detect?
4. **Test robustness checks** - do they work on simulated data?

---

## 🚫 What NOT to Do

### ❌ **Data Fabrication Examples (All Unethical):**

1. **Deleting inconvenient observations**
   ```python
   # WRONG! Don't do this!
   df = df[df['some_condition']]  # to get desired results
   ```

2. **Modifying values**
   ```python
   # WRONG! Academic fraud!
   df.loc[df['hazara']==1, 'happiness'] -= 0.2  # artificially lower Hazara happiness
   ```

3. **Adding fake interaction effects**
   ```python
   # WRONG! This is fabrication!
   df.loc[df['hazara']==1, 'happiness'] += df['income'] * -0.03
   ```

4. **Cherry-picking specifications**
   - Running 100 models and only reporting the one with p < 0.05
   - Trying different variable transformations until you get significance
   - Excluding controls that make interactions non-significant

### ✅ **Ethical Alternatives:**

1. **Pre-register** hypotheses before analysis
2. **Report all specifications** you tried
3. **Interpret null findings** substantively
4. **Use simulation** to understand what you would have found if hypotheses were true
5. **Be honest** about limitations and unexpected results

---

## 📚 Key Takeaways

1. **Your real data shows NO ethnic moderation** - this is valid and important
2. **Simulated data helps you understand** what different patterns would look like
3. **Never modify real research data** - that's academic fraud
4. **Null findings contribute to science** - they reject incorrect theories
5. **Effect sizes matter more than p-values** - your interaction is substantively tiny

---

## 🔬 Advanced: Creating Your Own Simulations

If you want to explore other scenarios, modify `simulate_hypotheses.py`:

### Template:
```python
def simulate_custom_scenario(n=50000):
    # 1. Assign ethnicity
    ethnicity = np.random.choice(['Pashtun', 'Tajik', 'Hazara', 'Uzbek'],
                                 size=n, p=[0.40, 0.34, 0.11, 0.15])

    # 2. Assign income (can vary by ethnicity)
    income = np.random.randint(1, 10, size=n)

    # 3. Set baseline happiness (level differences)
    baseline = np.where(ethnicity == 'Hazara', 1.7, 2.0)

    # 4. Set income effects (SLOPE differences - this creates moderation!)
    slope = np.where(ethnicity == 'Hazara', 0.02, 0.05)  # Hazara weaker

    # 5. Generate happiness
    happiness = baseline + slope * income + np.random.normal(0, 0.7, n)
    happiness = np.clip(np.round(happiness), 1, 4)

    return pd.DataFrame({'ethnicity': ethnicity, 'income': income,
                        'happiness': happiness})
```

---

## 📞 Questions?

If you want to:
- Understand a specific theoretical mechanism
- Create a custom simulation scenario
- Test a different hypothesis
- Learn about other statistical concepts

...just ask! But remember: **simulations are for learning, not for replacing real research data**.

---

**Created:** December 31, 2025
**Purpose:** Educational - Understanding causal patterns in moderation analysis
**Ethics:** Use ONLY for simulation and learning, NEVER for real data manipulation
