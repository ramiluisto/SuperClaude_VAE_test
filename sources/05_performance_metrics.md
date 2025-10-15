# Performance Metrics: Strength, Power, and Endurance

## Countermovement Jump (CMJ)

### Normative Values

**Elite vs General Athletes**
- Source: https://journals.sagepub.com/doi/10.1177/1754337120971436
- Male athletes jump higher than females by 10.0 cm (24.2% difference, p < 0.001)
- Males have 17.9% greater body weight-normalized peak power

**PMC Study: CMJ Performance**
- Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC7241620/
- CMJ is practical, reliable test for lower-body power
- Frequently used across sports

**Confounding Factors**
- Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC3943730/
- **Body size confounds CMJ performance** (both CMJ and squat jump)
- **Countermovement depth** affects results in CMJ
- Must account for body weight when comparing athletes

**Output Sports Normatives**
- Source: https://www.outputsports.com/blog/how-do-your-scores-compare-to-normatives-from-thousands-of-athletes-personal-bests-in-power-jumps
- Provides percentile comparisons across thousands of athletes

### Typical Ranges

**Male athletes**:
- Elite: 40-60 cm
- Good: 30-45 cm
- Average: 20-35 cm

**Female athletes**:
- Elite: 30-50 cm
- Good: 25-40 cm
- Average: 15-30 cm

**Current schema**: 13.4-44.6 cm (mean: 27.2 ± 6.4)

### Issues:

1. **Lower bound too low**: 13.4 cm is poor even for untrained individuals
2. **Upper bound too low**: 44.6 cm misses elite male athletes (50-60 cm)
3. **No gender separation**: Males average ~10 cm higher
4. **Should be body-weight normalized**: CMJ/weight or use relative power

## One Repetition Maximum (1RM)

### Standards and Ranges

**ExRx Standards**
- Source: https://exrx.net/Testing/WeightLifting/StrengthStandards
- Adult standards (>18 years) for competitive weightlifters/powerlifters
- Based on body weight categories

**Strength Level Standards**
- Source: https://strengthlevel.com/strength-standards/bench-press/lb
- Based on 46,779,991 lifts
- Male average: 217 lb (98 kg) bench press
- Female average: 111 lb (50 kg) bench press

**Legion Athletics Standards**
- Source: https://legionathletics.com/strength-standards/
- Chin-up/pull-up: 8 reps bodyweight or 1 rep with bodyweight + 20%
- Sport and age-specific standards

### Body Weight Ratios

**General strength standards** (1RM / bodyweight):

**Males**:
- Bench press: 1.0-1.5× bodyweight
- Squat: 1.5-2.5× bodyweight
- Deadlift: 2.0-3.0× bodyweight

**Females**:
- Bench press: 0.5-1.0× bodyweight
- Squat: 1.0-1.8× bodyweight
- Deadlift: 1.5-2.5× bodyweight

**Current schema**: one_rm: 92.5-250.0 kg (mean: 165.5 ± 35.7)
- Constraint: "one_rm >= weight" ✓ Reasonable minimum
- Missing: "one_rm <= 3.5 × weight" for upper bound

### Issues:

1. **1RM type unclear**: Squat? Deadlift? Bench? Combined total?
2. **Range suggests squat or deadlift**: 165.5 kg average reasonable for squat
3. **Upper bound (250 kg) reasonable** for strong male athlete squat
4. **Lower bound (92.5 kg)** reasonable for female athletes
5. **Should correlate with body weight**: r ~ 0.7-0.8

## Maximum Heart Rate

### Age-Prediction Formulas

**Common Equations**
- Source: http://saric.us/echonomy/Maximum%20Heart%20Rate.htm
- **Fox & Haskell (1970)**: HRmax = 220 - age (±10 bpm SD)
- **Tanaka et al. (2001)**: HRmax = 208 - 0.7 × age (more accurate)
- **Gellish**: HRmax = 207 - 0.7 × age
- **Arena**: HRmax = 209.3 - 0.7 × age
- **Astrand**: HRmax = 216.6 - 0.84 × age

**Accuracy Study**
- Source: https://pubmed.ncbi.nlm.nih.gov/29599724/
- Fox formula overestimates HRmax in women by ~5 bpm
- Fox underestimates HRmax in men by ~3 bpm
- **Tanaka formula most accurate** for general population

**Current schema**: hr_max: 162-213 bpm (mean: 186.6 ± 9.8)

### Issues:

1. **Age dependence not modeled**: Should use age-based formula
2. **Current range reasonable** for ages 20-49 (schema age range)
   - Age 20: ~205 bpm (208 - 0.7×20 = 194)
   - Age 49: ~174 bpm (208 - 0.7×49 = 174)
3. **Standard deviation too small**: Should be ~10-12 bpm
4. **Individual variation large**: ±10-20 bpm from formula

### Recommendation:
```python
# Age-based with individual variation
hr_max = (208 - 0.7 × age) + N(0, 10)  # Tanaka formula + noise
# Constrain to reasonable bounds
hr_max = clip(hr_max, 150, 220)
```

## Lactate Threshold and Velocity Relationships

### Lactate Threshold vs VO2max

**Reddit Discussion**
- Source: https://www.reddit.com/r/AdvancedRunning/comments/xawmzp/
- Lactate threshold trainable to higher percentage of VO2max
- Speed at lactate threshold wins endurance races

**Technogym Analysis**
- Source: https://www.technogym.com/gb/newsroom/vo2max-vs-lactate-threshold/
- VO2max determines if you can be pro (>75 ml/kg/min or 6 W/kg for cyclists)
- Both metrics important for cyclists

**Runners Connect Study**
- Source: https://runnersconnect.net/lactate-vo2max/
- **Lactate threshold**: correlation 0.91 with marathon performance
- **VO2max**: correlation 0.63 with marathon performance (lower!)
- Recreational runners: focus 70% on threshold, 30% on VO2max

**PubMed: Times to Exhaustion**
- Source: https://pubmed.ncbi.nlm.nih.gov/8001542/
- Lactate threshold (LT) defined at ~4 mM lactate
- Expressed as %VO2max
- Typically occurs at 60-85% VO2max depending on training

### Velocity Thresholds

**Current schema relationships**:
- VAerT (aerobic threshold): 7.0-15.0 km/h (mean: 11.6 ± 1.4)
- VAnT (anaerobic threshold): 8.0-15.9 km/h (mean: 12.4 ± 1.4)
- Vmax (maximum velocity): 10.6-19.0 km/h (mean: 15.0 ± 1.7)
- Constraint: "vaert < vant < vmax" ✓

### Typical Relationships

**As percentage of Vmax**:
- VAerT: 65-75% of Vmax
- VAnT: 75-88% of Vmax
- Typical gaps: VAnT - VAerT = 0.5-1.5 km/h

**As percentage of VO2max**:
- Aerobic threshold: ~60-70% VO2max
- Anaerobic threshold: ~75-88% VO2max
- Vmax occurs at ~95-100% VO2max

**Current schema assessment**:
- Mean VAerT: 11.6 km/h (77% of Vmax mean) ✗ Too high, should be ~70%
- Mean VAnT: 12.4 km/h (83% of Vmax mean) ✓ Reasonable
- Overlap in ranges creates unrealistic scenarios

### Issues:

1. **Ranges overlap too much**:
   - VAerT max (15.0) > VAnT min (8.0) - allows VAerT > VAnT
   - Constraint enforcement occurs post-generation, inefficient

2. **Means too close**:
   - VAerT mean: 11.6, VAnT mean: 12.4 (gap: 0.8 km/h) - reasonable
   - But independent sampling creates many violations

3. **Should be derived from Vmax**:
```python
vmax = sample(10.6, 19.0)
vant = vmax × uniform(0.75, 0.88)  # 75-88% of vmax
vaert = vant × uniform(0.85, 0.95)  # 85-95% of vant
```

## Recommendations

### 1. CMJ Height
```python
# Gender-specific
if gender == 'male':
    cmj = normal(35, 8)  # 20-50 cm range
else:
    cmj = normal(27, 7)  # 15-40 cm range

# Clip to realistic bounds
cmj = clip(cmj, 15, 60)

# Should correlate with weight (negative, r ~ -0.3)
# Should correlate with 1RM (positive, r ~ 0.4)
```

### 2. One Repetition Maximum
```python
# Assume 1RM is squat or deadlift
# Ratio to bodyweight typically 1.5-3.0

if gender == 'male':
    ratio = uniform(1.8, 2.8)
else:
    ratio = uniform(1.3, 2.0)

one_rm = weight × ratio
one_rm = clip(one_rm, weight, weight × 3.5)
```

### 3. Maximum Heart Rate
```python
# Age-based Tanaka formula
hr_max = 208 - 0.7 × age + normal(0, 10)
hr_max = clip(hr_max, 150, 220)
```

### 4. Velocity Thresholds (Hierarchical)
```python
# Sample vmax first
vmax = normal(15.0, 1.7)

# VAnT as percentage of Vmax
vant_pct = uniform(0.75, 0.88)
vant = vmax × vant_pct

# VAerT as percentage of VAnT
vaert_pct = uniform(0.85, 0.95)
vaert = vant × vaert_pct

# Ensures vaert < vant < vmax by construction
```

## Citations

1. Sage Journals (2020). Countermovement jump performance in elite male and female athletes. https://journals.sagepub.com/doi/10.1177/1754337120971436

2. PMC (2020). A Comparison of Lower Body Power Characteristics. https://pmc.ncbi.nlm.nih.gov/articles/PMC7241620/

3. PMC (2013). Body size and countermovement depth confound relationship. https://pmc.ncbi.nlm.nih.gov/articles/PMC3943730/

4. Output Sports. Normatives in CMJ Testing. https://www.outputsports.com/blog/how-do-your-scores-compare-to-normatives-from-thousands-of-athletes-personal-bests-in-power-jumps

5. ExRx. Weightlifting Performance Standards. https://exrx.net/Testing/WeightLifting/StrengthStandards

6. Strength Level. Bench Press Standards. https://strengthlevel.com/strength-standards/bench-press/lb

7. Legion Athletics. Strength Standards. https://legionathletics.com/strength-standards/

8. Saric. Maximum Heart Rate Equations. http://saric.us/echonomy/Maximum%20Heart%20Rate.htm

9. PubMed (2018). Age-Predicted Maximal Heart Rate in Recreational Marathon Runners. https://pubmed.ncbi.nlm.nih.gov/29599724/

10. Reddit AdvancedRunning. Question about relation between VO2 max and aerobic threshold. https://www.reddit.com/r/AdvancedRunning/comments/xawmzp/

11. Technogym. VO2max vs lactate threshold. https://www.technogym.com/gb/newsroom/vo2max-vs-lactate-threshold/

12. Runners Connect. Lactate Threshold vs VO2 Max. https://runnersconnect.net/lactate-vo2max/

13. PubMed (1994). Times to exhaustion at 100% of velocity at VO2max. https://pubmed.ncbi.nlm.nih.gov/8001542/
