# Training Intensity Distribution

## The 80/20 and Polarized Training Model

### Core Concept

**Polarized Training Philosophy**
- Source: https://www.8020endurance.com/new-study-strikes-fatal-blow-to-80-20-training-philosophy/
- **80% of training at low intensity** (Zone 1-2)
- **20% of training at high intensity** (Zone 5+)
- Little to no time in "moderate" zones (3-4)

**OpenLearn Definition**
- Source: https://www.open.edu/openlearn/health-sports-psychology/training-endurance-sport-and-fitness/content-section-6.1
- Polarised = 80/20 training
- **80% in Zone 1** (low to moderate intensity)
- **15-20% in Zone 3** (high intensity)
- Minimal time in Zone 2 (moderate)

**Reddit Triathlon Community**
- Source: https://www.reddit.com/r/triathlon/comments/u70jd1/confusion_about_8020_polarized_training/
- 80% of **total time** at low intensity (Z1-2)
- 20% at high intensity (Z5+)
- Little to no time in zones 3-4 (threshold)

### Research Evidence

**Festa et al. Study**
- Source: https://www.8020endurance.com/new-study-strikes-fatal-blow-to-80-20-training-philosophy/
- Polarized group showed bigger improvements in:
  - Body composition
  - VO2max
  - Time-trial performance (most important metric)
- Focused endurance group had bigger gains in:
  - Running economy
  - Velocity at VO2max
- **Conclusion**: 80/20 effective even at low training volume (~30 min/day)
- "Several studies show 80/20 allows greater performance improvements"
- "Necessary for high-volume athletes to prevent overtraining"

**Cycling-Specific Application**
- Source: https://join.cc/cycling-tips/polarized-training-cycling
- Polarized training improves sweet spot endurance
- Promotes effective training adaptations
- Allows adequate recovery time
- Reduces overtraining risk vs repeated high-intensity workouts

**TrainerRoad Forum Discussion**
- Source: https://www.trainerroad.com/forum/t/great-thread-on-80-20-and-training-intensity-distribution-made-me-think-really-hard-d/67574
- Polarized (POL) Training Intensity Distribution (TID)
- Emphasizes high-volume low-intensity in Zone 1 (<first lactate threshold)
- Extensive discussion on implementation and monitoring

## Intensity Zone Definitions

### Three-Zone Model

**Zone 1 (Low)**: Below aerobic threshold
- Heart rate: <70-75% HRmax
- Pace: Conversational, easy
- Lactate: <2 mmol/L
- **Typical distribution**: 70-85% of training time

**Zone 2 (Moderate)**: Between aerobic and anaerobic thresholds
- Heart rate: 75-85% HRmax
- Pace: Comfortably hard, tempo
- Lactate: 2-4 mmol/L
- **Typical distribution**: 5-15% of training time (minimized in polarized)

**Zone 3 (High)**: Above anaerobic threshold
- Heart rate: >85% HRmax
- Pace: Hard to very hard, intervals
- Lactate: >4 mmol/L
- **Typical distribution**: 10-20% of training time

## Current Schema Analysis

**Current schema intensity percentages**:
- low_intensity_pct: 24.65-100.0% (mean: 83.24 ± 11.26%)
- moderate_intensity_pct: 0.0-72.62% (mean: 13.74 ± 10.01%)
- high_intensity_pct: 0.0-19.29% (mean: 3.02 ± 2.95%)

### Issues:

1. **Mean distribution (83/14/3)**:
   - Reasonably close to polarized model ✓
   - But "moderate" too high for true polarized (should be <10%)
   - "High" intensity too low (should be 10-20%)

2. **Ranges too extreme**:
   - Low: 24.65-100% - allows 100% low intensity (very rare)
   - Moderate: 0.0-72.62% - allows 72.62% moderate (contradicts polarized)
   - High: 0.0-19.29% - allows 0% high intensity (no HIIT = poor training)

3. **Distribution shape**:
   - Should be **skewed/constrained**, not uniform
   - Most athletes cluster around 75-85% low, 5-10% moderate, 10-20% high
   - Extreme distributions (100% low, 70% moderate) unrealistic

4. **Missing training type dependency**:
   - Endurance athletes: More polarized (85/5/10)
   - Mixed/team sports: Less polarized (70/15/15)
   - Strength athletes: Different distribution entirely

## Realistic Intensity Distributions

### Endurance Athletes (Polarized Model)

**Target**: 80-85% low, 5-10% moderate, 10-15% high

```python
# Beta distributions to create realistic skew
low_pct = beta(a=20, b=3) × 50 + 50  # Concentrated 70-90%
high_pct = beta(a=3, b=8) × 20 + 5   # Concentrated 5-20%
moderate_pct = 100 - low_pct - high_pct  # Residual
```

**Typical values**:
- 75% low, 10% moderate, 15% high
- 80% low, 5% moderate, 15% high
- 85% low, 8% moderate, 7% high

### Recreational/Mixed Athletes

**Target**: 70-80% low, 10-20% moderate, 10-15% high

```python
# More variation, less strictly polarized
low_pct = beta(a=15, b=4) × 40 + 50  # 60-85%
high_pct = beta(a=3, b=6) × 18 + 5   # 5-20%
moderate_pct = 100 - low_pct - high_pct
```

**Typical values**:
- 70% low, 18% moderate, 12% high
- 75% low, 12% moderate, 13% high
- 78% low, 10% moderate, 12% high

## Correlation with Other Variables

### Training Intensity Should Correlate With:

1. **VO2max** (positive with high intensity %):
   - r ~ 0.2-0.4
   - More high-intensity → higher VO2max

2. **Training volume** (negative with high intensity %):
   - r ~ -0.3 to -0.5
   - High volume → more low intensity (polarized)
   - Low volume → can handle more high intensity

3. **Endurance group** (positive with low intensity %):
   - Higher endurance group → more polarized
   - r ~ 0.3-0.5

4. **HRV** (positive with low intensity %):
   - More low intensity → better recovery → higher HRV
   - r ~ 0.2-0.4

5. **Lactate threshold velocity** (positive with moderate intensity %):
   - Moderate = threshold training
   - Improves threshold velocity
   - r ~ 0.3-0.5

## Recommendations

### 1. Tighter Ranges for Athlete Cohort

**Instead of**:
- Low: 24.65-100.0% (mean: 83.24)
- Moderate: 0.0-72.62% (mean: 13.74)
- High: 0.0-19.29% (mean: 3.02)

**Use** (polarized endurance model):
- Low: 65-90% (mean: 78-80%)
- Moderate: 3-20% (mean: 8-12%)
- High: 5-25% (mean: 10-15%)

### 2. Enforce Minimum High Intensity

```python
# No athlete should have 0% high intensity
assert high_intensity_pct >= 5.0

# No athlete should have >30% moderate (breaks polarization)
assert moderate_intensity_pct <= 30.0

# No athlete should have <60% low (insufficient base)
assert low_intensity_pct >= 60.0
```

### 3. Use Constrained Sampling

**Current approach**: Independent Gaussian → normalize to 100%
**Problem**: Can generate extreme unrealistic distributions

**Better approach**: Dirichlet distribution
```python
# Dirichlet naturally sums to 1 (100%)
# Alpha parameters control concentration

# Polarized athletes
alpha = [25, 3, 5]  # Concentrates on low, minimal moderate
intensities = dirichlet(alpha) × 100

# Less polarized
alpha = [15, 5, 4]
intensities = dirichlet(alpha) × 100
```

### 4. Training Type Dependency

```python
# Based on endurance_group or athlete type

if endurance_group >= 5:  # High endurance
    alpha = [25, 3, 5]  # 80/10/10 polarized
elif endurance_group >= 3:  # Moderate endurance
    alpha = [18, 5, 4]  # 75/12/13 semi-polarized
else:  # Mixed training
    alpha = [14, 6, 4]  # 70/15/15 balanced
```

### 5. Volume-Intensity Relationship

```python
# High volume → more polarized
if training_avg_h_per_wk > 8:
    # Force more low intensity
    low_pct = uniform(75, 88)
    high_pct = uniform(8, 18)
    moderate_pct = 100 - low_pct - high_pct
else:
    # Lower volume can handle more intensity
    low_pct = uniform(65, 80)
    high_pct = uniform(10, 25)
    moderate_pct = 100 - low_pct - high_pct
```

## Summary Statistics from Research

**Well-established fact** (from Festa et al.):
- 80/20 intensity balance = best results for high-volume athletes
- Allows greater performance improvements
- Prevents overtraining and performance plateaus
- Effective even at low volumes (~30 min/day)

**Optimal distributions**:
- **Polarized (endurance)**: 80% low, 5% moderate, 15% high
- **Modified polarized**: 75% low, 10% moderate, 15% high
- **Balanced (team sports)**: 70% low, 15% moderate, 15% high

**Avoid**:
- >30% moderate intensity ("black hole" training)
- <5% high intensity (insufficient stimulus)
- <65% low intensity (insufficient aerobic base)

## Citations

1. 80/20 Endurance. New Study Strikes Fatal Blow to 80/20 Training Philosophy (Actually Supports It). https://www.8020endurance.com/new-study-strikes-fatal-blow-to-80-20-training-philosophy/

2. Coach Cycling. Polarized Training for Cycling. https://join.cc/cycling-tips/polarized-training-cycling

3. Reddit r/triathlon. Confusion about 80/20 polarized training. https://www.reddit.com/r/triathlon/comments/u70jd1/confusion_about_8020_polarized_training/

4. OpenLearn. 6.1 Polarised training (or 80/20 training). https://www.open.edu/openlearn/health-sports-psychology/training-endurance-sport-and-fitness/content-section-6.1

5. TrainerRoad Forum. Great thread on 80:20 and training intensity distribution. https://www.trainerroad.com/forum/t/great-thread-on-80-20-and-training-intensity-distribution-made-me-think-really-hard-d/67574
