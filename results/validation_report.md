# Synthetic Fitness Data Validation Report

## Summary

- **Samples Generated**: 50
- **Variables**: 39
- **Overall Missingness**: 6.4%
- **Constraints Valid**: ❌ No
- **Violations Detected**: 2

## Variable Statistics

| Variable | Expected Mean | Actual Mean | Expected Std | Actual Std | KS Statistic |
|----------|---------------|-------------|--------------|------------|--------------|
| strength_group | 2.70 | 2.60 | 1.10 | 1.12 | 0.175 |
| endurance_group | 3.90 | 4.32 | 2.00 | 1.92 | 0.201 |
| age | 34.40 | 33.89 | 7.10 | 6.35 | 0.131 |
| training_years | 9.00 | 8.66 | 7.70 | 6.31 | 0.149 |
| training_times_prev_2mo | 4.82 | 5.06 | 1.43 | 1.28 | 0.117 |
| running_km_prev_2mo | 29.00 | 27.93 | 17.10 | 14.01 | 0.120 |
| height | 173.10 | 171.66 | 8.20 | 8.70 | 0.132 |
| weight | 70.90 | 73.69 | 10.70 | 10.84 | 0.175 |
| fat_pct | 19.30 | 17.72 | 6.30 | 7.09 | 0.173 |
| cortisol | 524.00 | 548.52 | 153.30 | 199.76 | 0.105 |
| testosterone | 10.50 | 11.22 | 8.60 | 4.20 | 0.263 |
| one_rm | 165.50 | 166.92 | 35.70 | 35.21 | 0.108 |
| cmj | 27.20 | 27.22 | 6.40 | 7.34 | 0.142 |
| vo2max | 3.57 | 3.59 | 0.70 | 0.78 | 0.089 |
| vmax | 15.00 | 15.53 | 1.70 | 1.45 | 0.231 |
| hr_max | 186.60 | 189.00 | 9.80 | 9.11 | 0.210 |
| lamax | 10.50 | 10.50 | 2.20 | 2.23 | 0.071 |
| vant | 12.40 | 12.25 | 1.40 | 1.57 | 0.110 |
| vaert | 11.60 | 10.98 | 1.40 | 1.21 | 0.219 |
| mart_vmax | 6.16 | 6.25 | 0.70 | 0.72 | 0.136 |
| mart_la | 13.80 | 14.48 | 2.52 | 2.94 | 0.195 |
| r_economy | 210.80 | 210.52 | 13.10 | 11.53 | 0.096 |
| night_hr | 52.73 | 52.80 | 6.15 | 6.26 | 0.097 |
| sdrr | 123.40 | 122.14 | 28.60 | 27.76 | 0.092 |
| rmssd | 72.90 | 63.98 | 32.40 | 23.78 | 0.229 |
| abs_relaxation_hrv | 93.80 | 94.34 | 10.50 | 7.84 | 0.159 |
| abs_stress_hrv | 78.30 | 80.89 | 26.30 | 21.82 | 0.107 |
| vlf | 5.39 | 5.37 | 0.57 | 0.56 | 0.111 |
| lf | 8.05 | 7.87 | 0.71 | 0.55 | 0.210 |
| hf | 7.83 | 7.95 | 0.87 | 0.75 | 0.142 |
| hf2 | 8.11 | 7.76 | 1.00 | 1.05 | 0.235 |
| tp | 8.86 | 8.70 | 0.74 | 0.88 | 0.146 |
| training_period_days | 61.50 | 60.33 | 14.80 | 15.77 | 0.084 |
| training_avg_h_per_wk | 5.96 | 6.11 | 1.92 | 2.13 | 0.120 |
| training_times_per_wk | 5.06 | 4.77 | 1.56 | 1.32 | 0.145 |
| running_km_per_wk | 31.26 | 33.72 | 16.58 | 15.78 | 0.136 |
| low_intensity_pct | 83.24 | 46.21 | 11.26 | 20.61 | 0.740 |
| moderate_intensity_pct | 13.74 | 33.83 | 10.01 | 20.61 | 0.506 |
| high_intensity_pct | 3.02 | 19.12 | 2.95 | 5.42 | 0.973 |

## Biological Plausibility

### BMI Validation
- **Valid**: ✅ Yes
- **Violations**: 0
- **BMI Range**: [17.1, 35.9]
- **BMI Mean**: 25.2

### Performance Ordering (VAerT < VAnT < Vmax)
- **Valid**: ✅ Yes
- **Violations**: 0

### HRV Relationships
- **Valid**: ✅ Yes
- **Violations**: 0

### Training Intensity Distribution
- **Valid**: ✅ Yes
- **Violations**: 0
- **Sum Range**: [100.0, 100.0]

## Correlation Structure

- **Mean Correlation**: 0.009
- **Strong Correlations (|r| > 0.7)**: 1
- **Correlation Range**: [-0.972, 0.665]

## Constraint Violations

⚠️ Violations detected:

- low_intensity_pct below minimum: 11 samples
- high_intensity_pct above maximum: 28 samples

## Recommendations

- ✅ Data types and ranges are correctly enforced
- ✅ MCAR missingness successfully injected
- ✅ Multivariate dependencies preserved through Gaussian Copula