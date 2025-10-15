# Body Composition and Anthropometric Normative Values

## Body Fat Percentage

### Gender-Specific Ranges for Athletes

**Marsden Weighing Analysis**
- Source: https://www.marsden-weighing.co.uk/blog/body-fat-percentage-athletes
- **Male athletes**: 6-13% body fat (typical)
- **Female athletes**: 14-20% body fat (typical)

**PMC Study: Female Athletes**
- Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC10670790/
- Fat-Free Mass (FFM) normative: 70-80% for females
- Skeletal Muscle Mass (SMM): 64-80% for females
- **Body Fat**: 20-30% range for female athletes

**PMC Study: Soccer Players**
- Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC5908334/
- Male soccer players: 10-18% body fat
- Female soccer players: 13-18% body fat
- Sport-specific variations substantial

**Lower Limits Study (2025)**
- Source: https://www.sciencedirect.com/science/article/abs/pii/S1094695025000046
- **Lower limits in competitive athletes**:
  - Males: ~10% whole-body fat mass
  - Females: ~16% whole-body fat mass
- Below these values: health risks increase

### Sport-Specific Variations

**Endurance athletes** (runners, cyclists):
- Males: 6-13%
- Females: 12-20%

**Strength/power athletes** (weightlifters, throwers):
- Males: 10-18%
- Females: 15-25%

**Mixed sports** (soccer, basketball):
- Males: 10-16%
- Females: 14-22%

## Issues with Current Schema

**Current schema**: fat_pct: 5.2-38.0% (mean: 19.3 ± 6.3%)

### Problems:

1. **Range too wide for athletes**:
   - 5.2% dangerously low (even for male endurance athletes, 6% is minimum)
   - 38% too high for athlete cohort (recreational level maybe, not trained)

2. **Mean of 19.3%**:
   - Appropriate for mixed gender population
   - But should be bimodal (male ~12%, female ~18%)

3. **Standard deviation of 6.3%**:
   - Too large, spans both gender distributions
   - Within-gender SD should be ~3-4%

4. **Missing gender stratification**:
   - Should have separate distributions for males and females
   - Current unimodal distribution unrealistic

## BMI Constraints

**Current schema**: BMI range [16, 40] enforced through weight adjustment

### Assessment:

**BMI = weight / (height/100)²**

**Athlete-specific BMI ranges**:
- Endurance athletes: 18-24
- Mixed sports: 20-26
- Strength athletes: 24-30 (muscle mass increases BMI)

**Current constraint of 40** is far too permissive for athlete population:
- BMI >30 is obese for general population
- Athletes with BMI >30 are typically strength/power athletes with high muscle mass
- BMI >35 rare even in heavyweight strength athletes

### Recommendation:

- **Tighten BMI constraint**: 17-32 for athlete cohort
- **Consider Fat-Free Mass Index (FFMI)** instead:
  - FFMI = lean_mass / height²
  - Males: 18-25 (athletes), 16-19 (general pop)
  - Females: 15-20 (athletes), 14-17 (general pop)

## Height and Weight Relationships

**Current schema**:
- Height: 152.5-188.0 cm (mean: 173.1 ± 8.2)
- Weight: 47.8-99.3 kg (mean: 70.9 ± 10.7)

### Gender-Specific Norms

**Male athletes** (typical):
- Height: 170-190 cm (mean: ~178 cm)
- Weight: 60-95 kg (mean: ~75 kg)
- BMI: 20-26

**Female athletes** (typical):
- Height: 155-180 cm (mean: ~168 cm)
- Weight: 50-75 kg (mean: ~62 kg)
- BMI: 19-25

### Issues:

1. **Height range**:
   - Lower bound 152.5 cm very low (below 5th percentile for adult females)
   - Upper bound 188.0 cm reasonable for males
   - Should have gender-specific ranges

2. **Weight range**:
   - 47.8 kg very light (underweight for most heights)
   - 99.3 kg appropriate for tall males or strength athletes
   - Should correlate with height and fat percentage

## Fat-Free Mass Index (FFMI)

**Calculation**: FFMI = (weight × (1 - fat_pct/100)) / (height/100)²

**Normative values**:
- Source: https://www.tandfonline.com/doi/full/10.1080/15502783.2024.2446575

**Males** (university athletes):
- Range: 15.6 - 26.8 kg/m²
- Mean: ~20-22 kg/m²
- Elite strength athletes: 23-26 kg/m²

**Females** (university athletes):
- Range: 14.1 - 22.6 kg/m²
- Mean: ~17-19 kg/m²
- Elite strength athletes: 20-22 kg/m²

## Realistic Distributions

### Body Fat Percentage

**Male athletes**:
```
Distribution: Normal or slight right-skew
Range: 7-20%
Mean: 12%
SD: 3%
```

**Female athletes**:
```
Distribution: Normal
Range: 13-28%
Mean: 18%
SD: 3.5%
```

### Weight-Height Relationship

**Should enforce**:
```python
# Expected weight given height and fat%
expected_weight = height² × (BMI_baseline + random_variation)

# BMI baseline by gender and training type
male_endurance: BMI 20-24
male_strength: BMI 24-28
female_endurance: BMI 19-23
female_strength: BMI 22-26
```

### Body Composition Constraints

**Enforce FFMI limits**:
```python
FFMI = (weight × (1 - fat_pct/100)) / (height/100)²

# Constraints
male_FFMI: 17-26 kg/m²
female_FFMI: 14-21 kg/m²

# Natural limit (non-steroid users)
FFMI < 25 for males, < 22 for females
```

## Recommendations

### 1. Separate Gender Distributions

**Fat percentage**:
- Male: 7-20%, mean 12%, SD 3%
- Female: 13-28%, mean 18%, SD 3.5%
- Use bimodal mixture, not unimodal

### 2. Tighter BMI Constraints

- Current [16, 40] → Recommended [17, 32]
- Adjust by athlete type:
  - Endurance: 18-25
  - Strength: 23-30

### 3. Add FFMI Validation

```python
FFMI = lean_mass / height²
assert 14 < FFMI < 26  # Covers both genders
```

### 4. Enforce Weight-Height-Fat Triangle

```python
# Three variables constrained:
BMI = weight / height²
fat_mass = weight × (fat_pct / 100)
lean_mass = weight - fat_mass
FFMI = lean_mass / height²

# Check consistency
assert 17 < BMI < 32
assert 14 < FFMI < 26
assert correlation(height, weight) > 0.6
```

### 5. Gender-Dependent Height/Weight

**Instead of**:
- Height: 152.5-188.0 cm (mixed)
- Weight: 47.8-99.3 kg (mixed)

**Use**:
- Male height: 165-195 cm, mean 178 cm
- Male weight: 60-100 kg, mean 75 kg
- Female height: 150-180 cm, mean 165 cm
- Female weight: 45-75 kg, mean 58 kg

## Citations

1. Marsden Weighing. Typical Body Fat Percentages of Different Athletes. https://www.marsden-weighing.co.uk/blog/body-fat-percentage-athletes

2. PMC (2023). Association between Variation in Body Fat Mass. https://pmc.ncbi.nlm.nih.gov/articles/PMC10670790/

3. PMC (2018). Differences between the sexes in athletes' body composition. https://pmc.ncbi.nlm.nih.gov/articles/PMC5908334/

4. ScienceDirect (2025). Evaluating lower limits of body fat percentage in athletes. https://www.sciencedirect.com/science/article/abs/pii/S1094695025000046

5. Taylor & Francis (2024). Multicomponent body composition of university club sport athletes. https://www.tandfonline.com/doi/full/10.1080/15502783.2024.2446575
