# Hormone Normative Values: Testosterone and Cortisol

## Testosterone

### Gender-Specific Reference Ranges

**WADA Guidelines for Transgender Athletes**
- Source: https://www.wada-ama.org/sites/default/files/resources/files/tuec_transgender_version1.0.pdf
- Source: https://www.wada-ama.org/sites/default/files/2022-01/TUE%20Physician%20Guidelines_Transgender%20Athletes_Final%20%28January%202022%29.pdf

**Normal Reference Ranges**:
- **Males**: 8.0 - 31.2 nmol/L (consistent with schema upper bound)
- **Females**: 0.5 - 3.0 nmol/L (consistent with schema range)
- **Note**: Peak testosterone (24-48h post-injection) can transiently exceed upper limit
- **Lower limit for females**: No established lower limit; some women naturally very low

### Athletic Population Specifics

**Study: Testosterone/Cortisol Ratio in Master Athletes**
- Source: https://www.frontiersin.org/journals/sports-and-active-living/articles/10.3389/fspor.2024.1466619/full
- Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC11646765/
- Age range: 43-57 years (master athletes)
- Individual variation significant, particularly on race day
- Testosterone/cortisol (T/C) ratio correlated with performance

**Gender Effects**:
- Source: https://www.sciencedirect.com/science/article/abs/pii/S1090513801001003
- Testosterone-behavior relationships studied extensively in males, less in females
- Female competitive athletes show different hormonal profiles

### Distribution Type

- **Recommended**: Log-normal distribution (already in schema ✓)
- Testosterone naturally skewed right due to biological floor at zero
- Large coefficient of variation especially in females

## Cortisol

### Reference Ranges for Athletes

**Study: Cortisol in Master Athletes**
- Source: https://www.frontiersin.org/journals/sports-and-active-living/articles/10.3389/fspor.2024.1466619/full
- Cortisol frequently elevated in elite athletes vs. less trained individuals
- Measured during testing, training, and competition
- Individual day (race day) shows specific hormonal patterns

**Current Schema**: 233.0 - 1142.0 nmol/L (mean: 524.0 ± 153.3)

### Key Findings:

1. **Timing matters**: Morning cortisol highest, decreases through day
2. **Training stress**: Elevated cortisol indicates training load/stress
3. **Individual variation**: Large inter-individual differences
4. **T/C ratio more important**: Ratio better predictor than absolute values

### Distribution Type

- **Recommended**: Log-normal distribution (already in schema ✓)
- Cortisol has biological floor and right skew
- Coefficient of variation typically 20-30%

## Issues with Current Schema

### Testosterone
**Current schema**: 0.0 - 31.2 nmol/L (mean: 10.5 ± 8.6)

**Problems**:
1. **Unimodal distribution unrealistic**: Should be bimodal (male/female peaks)
2. **Mean of 10.5 nmol/L**: Falls between male (~15-20) and female (~1.5) means
3. **Standard deviation of 8.6**: Extremely large, spans both gender distributions
4. **Gender-dependent ranges defined but not enforced** in generation

**Realistic distributions**:
- Males: 15-25 nmol/L (±5-8 nmol/L SD), log-normal
- Females: 1.0-2.0 nmol/L (±0.5-1.0 nmol/L SD), log-normal
- **Should model as mixture distribution**, not single distribution

### Cortisol
**Current schema**: 233.0 - 1142.0 nmol/L (mean: 524.0 ± 153.3)

**Assessment**: Reasonable range
- Upper bound (1142) consistent with high stress/morning samples
- Lower bound (233) consistent with evening/low stress
- Mean (~524) reasonable for mixed timing samples
- Standard deviation (~153) appropriate for variation

**Minor improvements**:
1. Could narrow range if measuring at standardized time (e.g., morning only: 400-800 nmol/L)
2. T/C ratio could be added as derived variable for validation

## Recommendations

### 1. Testosterone Generation Strategy

**Option A: Mixture Model (Preferred)**
```python
# Sample gender first
gender = np.random.binomial(1, p_male)  # e.g., p_male = 0.5

if gender == 1:  # Male
    testosterone = lognormal(mean_log=2.8, sigma=0.3)  # ~16 nmol/L median
else:  # Female
    testosterone = lognormal(mean_log=0.4, sigma=0.4)  # ~1.5 nmol/L median
```

**Option B: Conditional Distribution**
```python
# Use testosterone range to infer gender
# If testosterone > 6: likely male
# If testosterone < 6: likely female
# Ensure consistency with other gender-dependent variables
```

### 2. Cortisol Adjustments

**Minor refinements**:
- Keep log-normal distribution ✓
- Consider time-of-day standardization (narrow range to 400-700 if morning samples)
- Add T/C ratio as derived variable: ratio = testosterone / cortisol × 1000
  - Typical T/C ratio: 0.35-0.8 (lower = overtraining risk)

### 3. Correlation Constraints

**Testosterone should correlate with**:
- Lean body mass (positive, r~0.3-0.5)
- Strength metrics (1RM, CMJ) (positive, r~0.2-0.4)
- Fat percentage (negative, r~-0.2 to -0.4)

**Cortisol should correlate with**:
- Training volume (positive, r~0.2-0.3)
- Recovery metrics (HRV) (negative, r~-0.2 to -0.3)
- Inversely with testosterone (competitive binding)

## Citations

1. WADA (2021). TUE Physician Guidelines: Transgender Athletes. https://www.wada-ama.org/sites/default/files/resources/files/tuec_transgender_version1.0.pdf

2. WADA (2022). TUE Physician Guidelines: Transgender Athletes (Updated). https://www.wada-ama.org/sites/default/files/2022-01/TUE%20Physician%20Guidelines_Transgender%20Athletes_Final%20%28January%202022%29.pdf

3. Frontiers in Sports and Active Living (2024). Testosterone/cortisol ratio: gender effect and prediction of podium results in beach sprint master rowers. https://www.frontiersin.org/journals/sports-and-active-living/articles/10.3389/fspor.2024.1466619/full

4. PMC (2024). Testosterone/cortisol ratio study. https://pmc.ncbi.nlm.nih.gov/articles/PMC11646765/

5. ScienceDirect (2001). Testosterone, cortisol, and women's competition. https://www.sciencedirect.com/science/article/abs/pii/S1090513801001003
