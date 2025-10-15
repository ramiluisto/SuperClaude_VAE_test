# Heart Rate Variability (HRV) Normative Values

## Overview of HRV Metrics

**Primary Source**: An Overview of Heart Rate Variability Metrics and Norms (PMC, 2017)
- https://pmc.ncbi.nlm.nih.gov/articles/PMC5624990/
- Comprehensive review of HRV measurements and normative values

### Key HRV Metrics in Schema

1. **SDRR** (Standard Deviation of RR intervals): 72.6-214.6 ms (mean: 123.4 ± 28.6 ms)
2. **RMSSD** (Root Mean Square of Successive Differences): 23.6-185.8 ms (mean: 72.9 ± 32.4 ms)
3. **Frequency domain**: VLF, LF, HF, HF2, TP (log-transformed ln(ms²))

## Normative Values for Athletes

### Time-Domain Metrics

**General Population vs Athletes**
- Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC6931675/
- **Athletes show**:
  - Higher mean RR intervals (lower resting HR)
  - Higher SDRR (greater variability)
  - Higher high-frequency (HF) power (parasympathetic dominance)

**Garmin HRV Status Baseline**
- Source: https://www.garmin.com/en-US/garmin-technology/health-science/hrv-status/
- Typical baseline: 33-45 ms range (for general population)
- **Athletes typically 50-100+ ms**

**Wearable Devices Reference Values**
- Source: https://www.researchgate.net/publication/393471933
- Consumer-grade (PPG-based): ±5-15 ms variation from ECG
- RMSSD most reliable metric for wearables
- Athletes: RMSSD 50-100 ms common, elite >100 ms

### Age and Training Effects

**TrainingPeaks Analysis**
- Source: https://www.trainingpeaks.com/coach-blog/explaining-hrv-numbers-age/
- **HRV declines exponentially with age**
- **Masters athletes** maintain HRV comparable to active 25-year-olds
- Baseline HRV (rolling average) correlates with performance changes
- Predicts future performance following training blocks

**Key Findings**:
- Sedentary 50-year-old: RMSSD ~20-30 ms
- Active 50-year-old athlete: RMSSD ~50-70 ms (similar to sedentary 25-year-old)
- Elite endurance athlete (any age): RMSSD 70-120 ms

## Relationships Between HRV Metrics

### RMSSD ≤ SDRR Constraint

**Mathematical Relationship**:
- RMSSD measures beat-to-beat variability (successive differences)
- SDRR measures overall variability (all differences from mean)
- **Theoretically**: RMSSD ≤ SDRR always holds
- **In practice**: Typically RMSSD ≈ 0.6-0.8 × SDRR

**Current schema constraint**: "rmssd <= sdrr" ✓ Correct

### Frequency Domain Relationships

**Log-transformed values in schema**:
- VLF: 4.06-6.99 ln(ms²) (mean: 5.39 ± 0.57)
- LF: 3.79-9.59 ln(ms²) (mean: 8.05 ± 0.71)
- HF: 5.06-10.16 ln(ms²) (mean: 7.83 ± 0.87)
- TP: 5.80-10.50 ln(ms²) (mean: 8.86 ± 0.74)

**Expected Relationships**:
1. **TP ≈ ln(VLF + LF + HF)**: Total power is sum of frequency bands
2. **LF/HF ratio**: Sympathovagal balance (0.5-3.0 typical, <1.0 for athletes)
3. **VLF < LF** in most cases (current schema has this ✓)
4. **HF dominant in athletes**: HF ≥ LF common in well-trained endurance athletes

### Night HR and HRV Relationship

**Current schema**: night_hr: 39.10-76.52 bpm (mean: 52.73 ± 6.15)

**Relationships**:
- **Night HR inversely correlated with RMSSD**: r = -0.5 to -0.7
- Lower night HR → Higher HRV (parasympathetic dominance)
- Athletes: night HR 40-55 bpm with RMSSD 60-100 ms
- Non-athletes: night HR 60-75 bpm with RMSSD 30-50 ms

## Issues with Current Schema

### 1. SDRR Range Too Wide
**Current**: 72.6-214.6 ms (mean: 123.4 ± 28.6 ms)
**Issue**: Upper bound (214.6 ms) extremely high, rare even in elite athletes
**Recommendation**: 60-180 ms for mixed athlete population

### 2. RMSSD Range Too Wide
**Current**: 23.6-185.8 ms (mean: 72.9 ± 32.4 ms)
**Issue**: Upper bound (185.8 ms) exceptionally rare
**Recommendation**: 30-130 ms for trained athletes

### 3. Frequency Domain Ranges

**Current VLF constraint**: "vlf < lf" ✓ Generally correct

**Issues**:
- VLF range (4.06-6.99) reasonable
- LF range (3.79-9.59) very wide - lower bound too low
- HF range (5.06-10.16) reasonable for athletes
- **Missing constraint**: TP should be approximately ln(exp(VLF) + exp(LF) + exp(HF))

### 4. Missing Age Effect

**Recommendation**: Incorporate age-related decline
- RMSSD decreases ~1 ms per year after age 30
- Baseline_RMSSD = 100 - 1.0 × (age - 25) for athletes

### 5. Night HR Too High on Average

**Current mean**: 52.73 bpm reasonable
**Current range**: 39.10-76.52 bpm
- Upper bound (76.52) too high for athlete cohort
- **Recommendation**: 38-65 bpm for trained athletes

## Realistic Distributions for Athletes

### Time-Domain (ms)
```
SDRR:  60-180 ms, mean ~110, SD ~25, right-skewed
RMSSD: 30-130 ms, mean ~65, SD ~22, right-skewed
```

### Frequency-Domain (ln(ms²))
```
VLF: 4.0-7.5,  mean ~5.5, SD ~0.6
LF:  6.0-9.5,  mean ~8.0, SD ~0.7
HF:  5.0-10.0, mean ~7.8, SD ~0.9
TP:  7.0-10.5, mean ~8.9, SD ~0.7
```

### Correlations
```
RMSSD vs SDRR:      r = 0.85-0.95 (very strong)
RMSSD vs Night_HR:  r = -0.5 to -0.7 (negative)
LF vs HF:           r = 0.3-0.5 (positive)
HRV vs Age:         r = -0.3 to -0.5 (negative)
HRV vs VO2max:      r = 0.2-0.4 (positive)
```

## Recommendations

### 1. Tighter Ranges for Athlete Population
- SDRR: 60-180 ms (remove extreme outliers >180)
- RMSSD: 30-130 ms (remove extreme outliers >130)
- Night HR: 38-65 bpm (athletes rarely >65)

### 2. Enforce Frequency Domain Math
```python
# After generating VLF, LF, HF:
TP_calculated = ln(exp(VLF) + exp(LF) + exp(HF))
# Use TP_calculated instead of independently sampling TP
```

### 3. Add Derived Constraints
```python
# LF/HF ratio
lf_hf_ratio = exp(LF - HF)  # Should be 0.5-2.5 for athletes

# RMSSD/SDRR ratio
rmssd_sdrr_ratio = RMSSD / SDRR  # Should be 0.55-0.85
```

### 4. Age-Adjusted Baseline
```python
# For RMSSD
age_factor = max(0.5, 1 - 0.01 × (age - 25))
RMSSD_baseline = 75 * age_factor  # Baseline decreases with age
```

## Citations

1. PMC (2017). An Overview of Heart Rate Variability Metrics and Norms. https://pmc.ncbi.nlm.nih.gov/articles/PMC5624990/

2. Garmin Technology. HRV Status. https://www.garmin.com/en-US/garmin-technology/health-science/hrv-status/

3. ResearchGate (2024). Normal reference values of HRV for short-term recordings by age, gender, physical activity. https://www.researchgate.net/publication/393471933

4. PMC (2019). Heart Rate Variability Indexes as a Marker of Chronic Adaptation in Athletes. https://pmc.ncbi.nlm.nih.gov/articles/PMC6931675/

5. TrainingPeaks. Explaining HRV Numbers and Age. https://www.trainingpeaks.com/coach-blog/explaining-hrv-numbers-age/
