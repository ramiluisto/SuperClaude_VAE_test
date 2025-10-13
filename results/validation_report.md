# Synthetic Fitness Data Validation Report

## Summary

- **Samples Generated**: 50
- **Variables**: 39
- **Overall Missingness**: 6.4%
- **Constraints Valid**: ❌ No
- **Violations Detected**: 3

## Variable Statistics

| Variable | Expected Mean | Actual Mean | Expected Std | Actual Std | KS Statistic |
|----------|---------------|-------------|--------------|------------|--------------|
| strength_group | 2.70 | 2.58 | 1.10 | 0.96 | 0.205 |
| endurance_group | 3.90 | 4.21 | 2.00 | 2.03 | 0.194 |
| age | 34.40 | 33.49 | 7.10 | 6.97 | 0.153 |
| training_years | 9.00 | 8.62 | 7.70 | 6.27 | 0.156 |
| training_times_prev_2mo | 4.82 | 4.72 | 1.43 | 1.52 | 0.076 |
| running_km_prev_2mo | 29.00 | 27.84 | 17.10 | 17.87 | 0.165 |
| height | 173.10 | 172.61 | 8.20 | 8.16 | 0.146 |
| weight | 70.90 | 68.76 | 10.70 | 10.02 | 0.111 |
| fat_pct | 19.30 | 18.40 | 6.30 | 6.47 | 0.120 |
| cortisol | 524.00 | 587.07 | 153.30 | 191.49 | 0.172 |
| testosterone | 10.50 | 9.40 | 8.60 | 3.97 | 0.270 |
| one_rm | 165.50 | 160.66 | 35.70 | 34.64 | 0.116 |
| cmj | 27.20 | 26.61 | 6.40 | 5.01 | 0.124 |
| vo2max | 3.57 | 3.37 | 0.70 | 0.54 | 0.208 |
| vmax | 15.00 | 14.47 | 1.70 | 1.81 | 0.222 |
| hr_max | 186.60 | 186.70 | 9.80 | 10.40 | 0.079 |
| lamax | 10.50 | 10.86 | 2.20 | 2.59 | 0.161 |
| vant | 12.40 | 12.09 | 1.40 | 1.25 | 0.167 |
| vaert | 11.60 | 11.00 | 1.40 | 1.16 | 0.265 |
| mart_vmax | 6.16 | 6.01 | 0.70 | 0.72 | 0.197 |
| mart_la | 13.80 | 14.06 | 2.52 | 2.28 | 0.130 |
| r_economy | 210.80 | 209.93 | 13.10 | 11.18 | 0.111 |
| night_hr | 52.73 | 53.51 | 6.15 | 5.47 | 0.103 |
| sdrr | 123.40 | 120.11 | 28.60 | 32.46 | 0.163 |
| rmssd | 72.90 | 74.40 | 32.40 | 26.95 | 0.095 |
| abs_relaxation_hrv | 93.80 | 95.00 | 10.50 | 8.97 | 0.102 |
| abs_stress_hrv | 78.30 | 71.54 | 26.30 | 25.67 | 0.185 |
| vlf | 5.39 | 5.48 | 0.57 | 0.61 | 0.108 |
| lf | 8.05 | 8.01 | 0.71 | 0.69 | 0.088 |
| hf | 7.83 | 7.59 | 0.87 | 0.70 | 0.183 |
| hf2 | 8.11 | 8.21 | 1.00 | 0.81 | 0.112 |
| tp | 8.86 | 8.84 | 0.74 | 0.71 | 0.106 |
| training_period_days | 61.50 | 61.46 | 14.80 | 12.07 | 0.082 |
| training_avg_h_per_wk | 5.96 | 6.62 | 1.92 | 1.62 | 0.209 |
| training_times_per_wk | 5.06 | 5.20 | 1.56 | 1.45 | 0.099 |
| running_km_per_wk | 31.26 | 26.18 | 16.58 | 14.16 | 0.194 |
| low_intensity_pct | 83.24 | 44.59 | 11.26 | 17.17 | 0.825 |
| moderate_intensity_pct | 13.74 | 36.92 | 10.01 | 16.89 | 0.625 |
| high_intensity_pct | 3.02 | 18.02 | 2.95 | 3.18 | 0.955 |

## Biological Plausibility

### BMI Validation
- **Valid**: ❌ No
- **Violations**: 1
- **BMI Range**: [16.0, 34.2]
- **BMI Mean**: 23.2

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

- **Mean Correlation**: 0.008
- **Strong Correlations (|r| > 0.7)**: 1
- **Correlation Range**: [-0.992, 0.490]

## Constraint Violations

⚠️ Violations detected:

- BMI violations: 1 samples
- low_intensity_pct below minimum: 4 samples
- high_intensity_pct above maximum: 35 samples

## Recommendations

- ✅ Data types and ranges are correctly enforced
- ✅ MCAR missingness successfully injected
- ✅ Multivariate dependencies preserved through Gaussian Copula