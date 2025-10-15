# VO2max Normative Values and Distributions

## Key Findings

### Gender Differences in VO2max

**Study: Gender Differences in Maximal Aerobic Capacity (UNI, 2015)**
- Source: https://scholarworks.uni.edu/cgi/viewcontent.cgi?article=2806&context=etd
- Male trained junior athletes: 58.04 ± 4.89 ml/kg/min (absolute: 3986 ± 380 ml/min)
- Female trained junior athletes: 53.21 ± 3.75 ml/kg/min (absolute: 2616 ± 441 ml/min)
- Significant difference: p < 0.05 for both relative and absolute values
- Combined: 55.33 ± 4.82 ml/kg/min

### Normalization by Body Composition

**Study: Normalizing VO2max to Body Composition**
- Source: https://journals.lww.com/10.1249/01.mss.0000487996.93207.10
- **Critical finding**: Gender differences in VO2max disappear when normalized by lean body mass (LBM)
- Implication: Absolute VO2max differences driven primarily by muscle mass differences

**Study: Gender Difference in Aerobic Capacity (PMC, 2016)**
- Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC5198313/
- After controlling for body fat (BF), BMI, and hemoglobin (Hb):
  - Gender-related variance in VO2max/LBM reduced to 16.03%
  - Most differences explained by body composition and blood oxygen capacity
- VO2max/BSA (body surface area) shows minimal gender differences

### Sport-Specific VO2max Ranges

**INSCYD VO2max Charts**
- Source: https://inscyd.com/article/vo2max-charts-by-age-gender-sport/
- Provides age, gender, and sport-specific normative ranges
- Elite endurance athletes: 65-85 ml/kg/min (males), 60-75 ml/kg/min (females)
- Recreational athletes: 40-55 ml/kg/min (males), 35-45 ml/kg/min (females)
- Age-related decline: ~5-10% per decade after age 30

### Allometric Scaling

**Current Schema Value**: "vo2max ∝ weight^0.75"
- This is based on Kleiber's law for metabolic scaling
- **More accurate for athletes**: VO2max scales more closely with lean body mass (LBM) than total body weight
- Research shows: VO2max (ml/min) ∝ LBM^0.67 to LBM^1.0 depending on training status

## Issues with Current Schema

**Current schema ranges**: 1.734 - 5.259 l/min (mean: 3.570 ± 0.702)
**Current schema relative**: ~50 ml/kg/min (assuming 70 kg average)

### Problems:
1. **Too narrow range**: Research shows 35-85 ml/kg/min is realistic across genders and training levels
2. **Allometric scaling oversimplified**: Should consider lean body mass, not just total weight
3. **Gender distributions not separated**: Males and females have different distributions that should be modeled separately
4. **Age effects missing**: No age-related decline incorporated

## Recommendations

1. **Separate male/female distributions**:
   - Males: 45-75 ml/kg/min (trained), 40-60 ml/kg/min (recreational)
   - Females: 40-65 ml/kg/min (trained), 35-50 ml/kg/min (recreational)

2. **Use bimodal distribution** reflecting gender mixture rather than single Gaussian

3. **Incorporate age effect**: VO2max = baseline - 0.5 × (age - 25) ml/kg/min

4. **Scale by lean body mass**: VO2max_abs = VO2max_rel × weight × (1 - fat_pct/100)

5. **Current absolute range too wide**: 1.734-5.259 L/min spans from sedentary female to elite male - unrealistic for "athlete" cohort

## Citations

1. University of Northern Iowa (2015). Gender Differences in Maximal Aerobic Capacity in Trained Junior Athletes. https://scholarworks.uni.edu/cgi/viewcontent.cgi?article=2806&context=etd

2. Medicine & Science in Sports & Exercise. Normalizing VO2max to Body Composition Eliminates Gender Differences. https://journals.lww.com/10.1249/01.mss.0000487996.93207.10

3. PMC (2016). Gender Difference in Aerobic Capacity and the Contribution by Body Composition. https://pmc.ncbi.nlm.nih.gov/articles/PMC5198313/

4. INSCYD (2024). VO2max Charts by Age, Gender, Sport and Athlete Fitness. https://inscyd.com/article/vo2max-charts-by-age-gender-sport/

5. PMC (2021). Sex Differences in VO2max and the Impact on Endurance-Exercise Performance. https://pmc.ncbi.nlm.nih.gov/articles/PMC9105160/
