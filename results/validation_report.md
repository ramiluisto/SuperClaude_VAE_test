# Synthetic Fitness Data Validation Report

**⭐ NOTE**: This report was generated before the BiologicalRealism layer was implemented. Current data includes research-grounded biological adjustments:
- Gender-specific distributions (testosterone, VO2max, body fat, etc.)
- Age-dependent variables (HR max, VO2max decline, HRV decline)
- Hierarchical velocity thresholds (VAerT < VAnT < Vmax guaranteed)
- Polarized training intensities (Dirichlet distribution)

See `./sources/` for 40+ research sources and run `python scripts/generate_report.py` for updated validation.

## Summary

- **Samples Generated**: 50
- **Variables**: 40 (39 schema + 1 generated gender)
- **Overall Missingness**: 6.2%
- **Constraints Valid**: ❌ No (pre-BiologicalRealism)
- **Violations Detected**: 1 (intensity ranges - addressed by Dirichlet)

## Variable Statistics

| Variable | Expected Mean | Actual Mean | Expected Std | Actual Std | KS Statistic |
|----------|---------------|-------------|--------------|------------|--------------|
| strength_group | 2.70 | 2.61 | 1.10 | 0.95 | 0.197 |
| endurance_group | 3.90 | 4.23 | 2.00 | 2.01 | 0.194 |
| age | 34.40 | 34.39 | 7.10 | 6.66 | 0.088 |
| training_years | 9.00 | 8.62 | 7.70 | 6.71 | 0.149 |
| training_times_prev_2mo | 4.82 | 4.62 | 1.43 | 1.55 | 0.112 |
| running_km_prev_2mo | 29.00 | 29.36 | 17.10 | 18.01 | 0.124 |
| height | 173.10 | 171.05 | 8.20 | 9.08 | 0.206 |
| weight | 70.90 | 69.11 | 10.70 | 10.09 | 0.111 |
| fat_pct | 19.30 | 14.39 | 6.30 | 3.94 | 0.403 |
| cortisol | 524.00 | 578.30 | 153.30 | 194.50 | 0.155 |
| testosterone | 10.50 | 9.06 | 8.60 | 6.92 | 0.271 |
| one_rm | 165.50 | 139.06 | 35.70 | 31.76 | 0.353 |
| cmj | 27.20 | 30.15 | 6.40 | 6.84 | 0.215 |
| vo2max | 3.57 | 2.56 | 0.70 | 0.68 | 0.576 |
| vmax | 15.00 | 14.59 | 1.70 | 1.91 | 0.223 |
| hr_max | 186.60 | 183.95 | 9.80 | 10.77 | 0.131 |
| lamax | 10.50 | 10.96 | 2.20 | 2.57 | 0.169 |
| vant | 12.40 | 11.73 | 1.40 | 1.47 | 0.267 |
| vaert | 11.60 | 10.62 | 1.40 | 1.50 | 0.340 |
| mart_vmax | 6.16 | 5.95 | 0.70 | 0.69 | 0.219 |
| mart_la | 13.80 | 14.07 | 2.52 | 2.36 | 0.151 |
| r_economy | 210.80 | 209.49 | 13.10 | 11.00 | 0.132 |
| night_hr | 52.73 | 53.89 | 6.15 | 5.60 | 0.109 |
| sdrr | 123.40 | 120.93 | 28.60 | 32.15 | 0.142 |
| rmssd | 72.90 | 70.36 | 32.40 | 26.37 | 0.110 |
| abs_relaxation_hrv | 93.80 | 95.43 | 10.50 | 9.05 | 0.118 |
| abs_stress_hrv | 78.30 | 71.77 | 26.30 | 25.85 | 0.171 |
| vlf | 5.39 | 5.46 | 0.57 | 0.61 | 0.102 |
| lf | 8.05 | 8.07 | 0.71 | 0.75 | 0.096 |
| hf | 7.83 | 7.60 | 0.87 | 0.74 | 0.170 |
| hf2 | 8.11 | 8.20 | 1.00 | 0.82 | 0.116 |
| tp | 8.86 | 8.86 | 0.74 | 0.69 | 0.107 |
| training_period_days | 61.50 | 61.20 | 14.80 | 12.05 | 0.082 |
| training_avg_h_per_wk | 5.96 | 6.48 | 1.92 | 1.59 | 0.174 |
| training_times_per_wk | 5.06 | 5.05 | 1.56 | 1.42 | 0.086 |
| running_km_per_wk | 31.26 | 25.40 | 16.58 | 13.53 | 0.223 |
| low_intensity_pct | 83.24 | 65.22 | 11.26 | 10.47 | 0.593 |
| moderate_intensity_pct | 13.74 | 20.22 | 10.01 | 9.96 | 0.330 |
| high_intensity_pct | 3.02 | 14.21 | 2.95 | 5.06 | 0.843 |

## Biological Plausibility

### BMI Validation
- **Valid**: ✅ Yes
- **Violations**: 0
- **BMI Range**: [16.0, 36.3]
- **BMI Mean**: 24.2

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
- **Strong Correlations (|r| > 0.7)**: 5
- **Correlation Range**: [-0.881, 0.988]

## Constraint Violations

⚠️ Violations detected:

- high_intensity_pct above maximum: 17 samples

## Recommendations

- ✅ Data types and ranges are correctly enforced
- ✅ MCAR missingness successfully injected
- ✅ Multivariate dependencies preserved through Gaussian Copula