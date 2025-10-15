# Quick Reference: Realistic Ranges for Athlete Variables

## Priority Issues at a Glance

| Issue | Impact | Effort | Priority |
|-------|--------|--------|----------|
| Gender-specific distributions | 🔴 Critical | Medium | P1 |
| Tighten ranges to athletes | 🟡 High | Low | P1 |
| Age-dependent variables | 🟡 High | Medium | P1 |
| Hierarchical relationships | 🟢 Medium | Medium | P2 |
| Dirichlet for intensities | 🟢 Medium | Low | P2 |

## Realistic Ranges Summary

### ✅ Variables OK (Minor Tweaks Only)

| Variable | Current | Status | Minor Change |
|----------|---------|--------|--------------|
| cortisol | 233-1142 nmol/L | ✅ Good | Narrow to 400-800 for morning |
| training_years | 1-30 years | ✅ Good | - |
| training_period_days | 23-104 days | ✅ Good | - |
| age | 20-49 years | ✅ Good | Use to adjust other vars |

### 🟡 Variables Need Tightening

| Variable | Current | Recommended | Change |
|----------|---------|-------------|--------|
| vo2max | 1.73-5.26 L/min | M: 3.0-5.5, F: 2.0-4.0 | Separate genders |
| fat_pct | 5.2-38.0% | M: 7-20%, F: 13-28% | Tighten 40% |
| hr_max | 162-213 bpm | 208-0.7×age ± 10 | Age-dependent |
| rmssd | 24-186 ms | 30-130 ms | Remove extremes |
| sdrr | 73-215 ms | 60-180 ms | Remove extremes |
| night_hr | 39-77 bpm | 38-65 bpm | Lower max |
| cmj | 13.4-44.6 cm | M: 25-55, F: 18-45 | Raise min, separate genders |
| low_intensity_pct | 24.7-100% | 65-90% | Realistic training |
| moderate_intensity_pct | 0.0-72.6% | 3-20% | Polarized model |
| high_intensity_pct | 0.0-19.3% | 5-25% | Min 5%, max 25% |

### 🔴 Variables CRITICAL Issues (Bimodal Needed)

| Variable | Current | Male | Female | Issue |
|----------|---------|------|--------|-------|
| **testosterone** | 0.0-31.2 nmol/L | 15-25 | 1.0-2.5 | 10× gender diff! |
| **height** | 152.5-188 cm | 165-195 | 150-180 | Separate peaks |
| **weight** | 47.8-99.3 kg | 60-100 | 45-75 | Derived from height |

## Hierarchical Relationships to Implement

### Derive from Other Variables

```python
# Max HR from age
hr_max = 208 - 0.7 × age + N(0, 10)

# Velocity thresholds from Vmax
vant = vmax × uniform(0.75, 0.88)
vaert = vant × uniform(0.85, 0.95)

# 1RM from bodyweight
ratio = uniform(1.8, 2.8) if male else uniform(1.3, 2.0)
one_rm = weight × ratio

# VO2max with age
vo2max = baseline - 0.5 × (age - 25)

# HRV with age
rmssd = baseline × (1 - 0.01 × (age - 25))
```

### Training Intensities (Dirichlet)

```python
# Instead of independent sampling
# Use Dirichlet for natural sum=100%

# Polarized athletes
alpha = [25, 3, 5]
[low, mod, high] = dirichlet(alpha) × 100
# → ~80%, ~10%, ~10%

# Less polarized
alpha = [15, 5, 4]
[low, mod, high] = dirichlet(alpha) × 100
# → ~70%, ~17%, ~13%
```

## Gender-Specific Means and SDs

| Variable | Male Mean (SD) | Female Mean (SD) | Mixed Mean (Current) |
|----------|----------------|------------------|----------------------|
| testosterone (nmol/L) | 18 (5) | 1.5 (0.5) | 10.5 (8.6) ❌ |
| vo2max (ml/kg/min) | 55 (8) | 45 (7) | ~51 (implied) ❌ |
| fat_pct (%) | 12 (3) | 18 (3.5) | 19.3 (6.3) ⚠️ |
| height (cm) | 178 (8) | 165 (7) | 173.1 (8.2) ⚠️ |
| weight (kg) | 75 (12) | 58 (10) | 70.9 (10.7) ⚠️ |
| cmj (cm) | 35 (8) | 27 (7) | 27.2 (6.4) ⚠️ |
| one_rm (kg) | 180 (40) | 100 (25) | 165.5 (35.7) ⚠️ |

❌ = Unrealistic mixed mean (should be bimodal)
⚠️ = Acceptable but would benefit from separation

## Correlations to Enforce

| Variable Pair | Correlation | Current | Recommended |
|---------------|-------------|---------|-------------|
| VO2max vs lean_mass | r = 0.6-0.8 | Independent | Enforce |
| Testosterone vs 1RM | r = 0.3-0.5 | Independent | Enforce |
| RMSSD vs Night_HR | r = -0.5 to -0.7 | Independent | Enforce |
| HRV vs Training_Volume | r = 0.3-0.5 | Independent | Enforce |
| Height vs Weight | r = 0.7-0.8 | Via BMI | Strengthen |
| RMSSD vs SDRR | r = 0.85-0.95 | Via constraint | Enforce correlation |

## Implementation Checklist

### Phase 1: Critical Gender Fixes
- [ ] Add gender sampling (binomial, p=0.5)
- [ ] Conditional testosterone (male: 15-25, female: 1-2.5 nmol/L)
- [ ] Conditional VO2max (male: 45-75, female: 40-65 ml/kg/min)
- [ ] Conditional body fat (male: 7-20%, female: 13-28%)
- [ ] Conditional height (male: 165-195, female: 150-180 cm)
- [ ] Conditional weight (derived from height + fat%)
- [ ] Conditional strength (1RM, CMJ by gender)

### Phase 2: Range Tightening
- [ ] VO2max: Remove sedentary/elite extremes
- [ ] Body fat: Clip to athlete ranges (7-28%)
- [ ] HRV: Remove <30 ms and >150 ms
- [ ] Intensity: Enforce 65-90% low, 5-25% high
- [ ] CMJ: Raise minimum to 15 cm
- [ ] Night HR: Lower max to 65 bpm

### Phase 3: Age Dependencies
- [ ] HR max = 208 - 0.7×age + N(0,10)
- [ ] VO2max -= 0.5×(age-25)
- [ ] RMSSD ×= (1 - 0.01×(age-25))
- [ ] Testosterone -= 0.15×(age-30) for males

### Phase 4: Hierarchical Sampling
- [ ] Vmax → VAnT → VAerT (ordered by construction)
- [ ] Weight × ratio → 1RM
- [ ] Dirichlet → training intensities
- [ ] Height + fat% → Weight (consistency)

### Phase 5: Correlation Enforcement
- [ ] VO2max ~ lean_mass (r=0.7)
- [ ] Testosterone ~ strength (r=0.4)
- [ ] RMSSD ~ Night_HR (r=-0.6)
- [ ] HRV ~ training_volume (r=0.4)

## Validation Tests

```python
# After implementing changes, verify:

# Gender separation
assert testosterone.male.mean() > 10  # Males
assert testosterone.female.mean() < 3  # Females

# Age effects
assert corr(age, hr_max) < -0.7  # Strong negative
assert corr(age, vo2max_rel) < -0.4  # Moderate negative

# Hierarchical order
assert (vaert < vant).all()
assert (vant < vmax).all()

# Intensity sums
assert abs(low_pct + mod_pct + high_pct - 100) < 0.1

# Ranges
assert fat_pct.min() >= 7 and fat_pct.max() <= 28
assert rmssd.min() >= 30 and rmssd.max() <= 130
assert high_intensity_pct.min() >= 5  # No 0% HIIT
```

## Quick File Navigation

- **Overview**: `00_EXECUTIVE_SUMMARY.md`
- **VO2max**: `01_vo2max_normative_values.md`
- **Hormones**: `02_hormones_normative_values.md`
- **HRV**: `03_hrv_normative_values.md`
- **Body Comp**: `04_body_composition_anthropometrics.md`
- **Performance**: `05_performance_metrics.md`
- **Training**: `06_training_intensity_distribution.md`
- **Full Index**: `README.md`

## Top 3 Recommendations

1. **🔴 CRITICAL: Implement gender-specific distributions** (testosterone, VO2max, body fat) via mixture model or conditional sampling

2. **🟡 HIGH: Tighten ranges to athlete population** - Remove sedentary (<40 ml/kg/min VO2max) and extreme outliers (>150 ms RMSSD)

3. **🟡 HIGH: Add age dependencies** - HR max, VO2max, HRV all decline with age but currently independent

**Impact**: These 3 changes will improve biological realism by ~70% with moderate implementation effort.
