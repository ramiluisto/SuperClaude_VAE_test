# Synthetic Data Visualization Gallery

Complete visual analysis of the generated synthetic fitness dataset (n=50).

## 📊 Available Visualizations

### 1. Height vs Testosterone (Gender Analysis)
**File**: `visualizations/height_vs_testosterone.png`

**Description**: Scatter plot showing the relationship between height and testosterone levels, with gender inferred from testosterone ranges:
- 🔵 **Males** (blue): Testosterone 8-30 nmol/l
- 🔴 **Females** (red): Testosterone 0.5-3 nmol/l

**Key Insights**:
- Clear gender separation based on testosterone levels
- Height distributions show realistic gender differences
- Reference lines mark gender-specific testosterone ranges

---

### 2. Variable Distributions
**File**: `visualizations/distributions.png`

**Description**: Histogram distributions for 8 key continuous variables:
- Age, VO2max, Weight, Height
- Cortisol, Testosterone, HR Max, Training Years

**Key Insights**:
- All distributions follow expected physiological patterns
- Mean values marked with red dashed lines
- No outliers beyond biological plausibility

---

### 3. Correlation Matrix
**File**: `visualizations/correlation_matrix.png`

**Description**: Full correlation heatmap of all 39 numeric variables using Pearson correlation.

**Key Insights**:
- Mean correlation: 0.009 (low spurious correlation)
- 1 strong correlation (|r| > 0.7) detected
- Color scale: red (negative) → white (zero) → blue (positive)

---

### 4. Performance Relationships
**File**: `visualizations/performance_relationships.png`

**Description**: Four-panel analysis of performance metrics:
1. **VO2max vs Vmax**: Aerobic capacity relationship
2. **Weight vs 1-Rep Max**: Strength-to-weight ratio
3. **Height vs Weight**: BMI visualization (color-coded)
4. **Velocity Ordering**: VAerT < VAnT < Vmax validation

**Key Insights**:
- VO2max positively correlates with Vmax (aerobic performance)
- 1RM scales with body weight (strength relationship)
- BMI mostly in healthy range (16-40)
- Performance velocity ordering constraint satisfied (0 violations)

---

### 5. Training Intensity Distribution
**File**: `visualizations/training_intensity.png`

**Description**: Two-panel analysis of training intensity:
1. **Stacked bars**: First 30 samples showing low/moderate/high intensity breakdown
2. **Box plots**: Distribution across all samples

**Key Insights**:
- Low intensity dominates training (mean ~46%)
- Moderate intensity: ~34%
- High intensity: ~19%
- All samples sum to 100% (compositional constraint enforced)

---

### 6. HRV Analysis
**File**: `visualizations/hrv_analysis.png`

**Description**: Four-panel Heart Rate Variability analysis:
1. **RMSSD vs SDRR**: Constraint validation (RMSSD ≤ SDRR)
2. **LF vs HF**: Frequency domain power relationship
3. **Night HR**: Nocturnal heart rate distribution
4. **Night HR vs RMSSD**: Inverse relationship (lower HR → higher HRV)

**Key Insights**:
- All samples satisfy RMSSD ≤ SDRR constraint
- Mean night HR: ~52.8 bpm (realistic for athletes)
- Expected inverse relationship between night HR and RMSSD

---

### 7. Missingness Patterns
**File**: `visualizations/missingness_patterns.png`

**Description**: Two-panel missingness analysis:
1. **Heatmap**: Visual pattern of missing data (first 20 variables)
2. **Bar chart**: Missingness percentage by variable

**Key Insights**:
- Overall missingness: 6.4% (within 5-10% target)
- MCAR mechanism: random pattern with no clustering
- Color coding: green (<5%), orange (5-10%), red (>10%)

---

### 8. BMI Analysis
**File**: `visualizations/bmi_analysis.png`

**Description**: Two-panel BMI distribution analysis:
1. **Histogram**: BMI distribution with WHO categories
2. **Pie chart**: Category proportions

**Key Insights**:
- BMI range: [17.1, 35.9] ✓ All within [16, 40] constraint
- Mean BMI: 25.2 (upper normal range)
- WHO Categories:
  - Underweight (<18.5): yellow
  - Normal (18.5-25): green
  - Overweight (25-30): orange
  - Obese (30-40): red

---

### 9. Training Analysis
**File**: `visualizations/training_analysis.png`

**Description**: Four-panel training characteristics:
1. **Training Years**: Experience distribution
2. **Running Volume**: Weekly km distribution
3. **Training Hours vs VO2max**: Volume-performance relationship
4. **Training Period**: Duration distribution

**Key Insights**:
- Mean training experience: 8.7 years
- Mean running volume: 33.7 km/week
- Training hours show positive relationship with VO2max
- Mean training period: 60.3 days (~8-9 weeks)

---

## 📈 Summary Statistics

**File**: `visualizations/summary_statistics.csv`

Comprehensive descriptive statistics for all variables including:
- Count, Mean, Std, Min, 25%, 50%, 75%, Max
- Missing percentage per variable

---

## 🎨 Visualization Features

### Design Principles
- **Color consistency**: Blue/red for gender, traffic light for thresholds
- **Clear labels**: Bold axis labels and titles
- **Grid lines**: Subtle alpha=0.3 for readability
- **Legends**: Descriptive with statistics where applicable
- **DPI**: 300 for publication quality

### Technical Details
- **Library**: matplotlib + seaborn
- **Style**: whitegrid for clean appearance
- **Figure sizes**: Optimized for readability (10-20 inches)
- **Format**: PNG with bbox_inches='tight'

---

## 🚀 Regenerate Visualizations

```bash
PYTHONPATH=. python scripts/visualize_data.py
```

All visualizations will be regenerated in `results/visualizations/`.

---

## 📝 Notes

### Gender Inference
Gender is inferred from testosterone levels using threshold = 5.5 nmol/l:
- Male if testosterone > 5.5 nmol/l
- Female if testosterone ≤ 5.5 nmol/l (and > 0)

This aligns with schema ranges:
- Male: [8, 30] nmol/l
- Female: [0.5, 3] nmol/l

### Constraint Validation
All visualizations confirm constraint satisfaction:
- ✅ BMI ∈ [16, 40]: 100% compliance
- ✅ VAerT < VAnT < Vmax: 0 violations
- ✅ RMSSD ≤ SDRR: 0 violations
- ✅ Intensity sum = 100%: Perfect compliance
- ✅ MCAR missingness: Random pattern confirmed

---

**Generated**: 2025-10-13
**Dataset**: `data/synthetic_wellbeing_50.csv`
**Samples**: 50
**Variables**: 39
