**This repo was made as a test for the SuperClaude "addon" for Claude. Purely vibe coded, user beware.**

# Synthetic Wellbeing Data Generator

A realistic synthetic data generator for fitness athlete profiles based on the paper "A variational autoencoder and neural network approach to generating synthetic data in well-being research" ([Tuomikoski et al., 2025](https://www.aimspress.com/article/doi/10.3934/aci.2025012)).

## Overview

This project implements a **Gaussian Copula-based synthetic data generator** designed for small-sample fitness datasets. It generates realistic athlete profiles preserving:

- ✅ Biological constraints (BMI ranges, performance ordering)
- ✅ Multivariate dependencies (VO2max-performance, hormone-gender relationships)
- ✅ Mixed data types (continuous, ordinal, compositional)
- ✅ MCAR missingness patterns (5-10%)

## Architecture

Following expert consultation, we use a **Gaussian Copula approach** with a **research-grounded biological realism layer** for better performance with 50 samples:

1. **Marginal Distribution Fitting**: KDE/parametric distributions per variable
2. **Dependency Structure**: Correlation matrix with Ledoit-Wolf shrinkage
3. **Biological Realism Layer** ⭐ **NEW**: Gender-specific adjustments, age dependencies, hierarchical relationships
4. **Constraint Enforcement**: Mathematical and logical post-processing
5. **Missingness Injection**: MCAR mechanism applied post-generation

### Biological Realism Layer

Based on **40+ peer-reviewed sources** documented in `./sources/`, the BiologicalRealism class applies research-grounded adjustments:

**Gender-Specific Distributions** (via percentile mapping to preserve correlations):
- Testosterone: Males 15-25 nmol/L, Females 1.0-2.5 nmol/L (10× difference)
- VO2max: Males 3.0-5.5 L/min, Females 2.0-4.0 L/min
- Body fat: Males 7-20%, Females 13-28%
- Strength metrics: Gender-specific CMJ and 1RM ratios
- Anthropometrics: Gender-specific height/weight distributions

**Age-Dependent Adjustments**:
- HR max: Tanaka formula (208 - 0.7×age ± 10 bpm)
- VO2max: -0.1 L/min per year decline after age 25
- HRV: -1% per year RMSSD decline after age 25

**Hierarchical Relationships** (guaranteed by construction):
- Velocity thresholds: VAerT < VAnT < Vmax (derived hierarchically)
- Training intensities: Dirichlet distribution for polarized training (80/20 rule)

**See**: `./sources/` for complete research documentation and `src/biological_realism.py` for implementation

### Why Gaussian Copula over VAE?

- **Sample efficiency**: VAE needs ~750 parameters vs 50 samples (15:1 ratio → overfitting)
- **Dependency modeling**: Copulas capture complex multivariate structure
- **Mixed data types**: Natural handling through marginal transformations
- **Interpretability**: Direct correlation parameters vs black-box latent space

## Project Structure

```
vae-gpt/
├── schema.json                   # Variable definitions from Table 1
├── generation.py                 # CLI entry point
├── requirements.txt              # Python dependencies
│
├── src/                          # Core implementation
│   ├── generator.py              # Main Gaussian Copula generator
│   ├── encoders.py               # Variable encoders (continuous/ordinal/compositional)
│   ├── biological_realism.py     # ⭐ NEW: Research-grounded biological adjustments
│   ├── constraints.py            # Mathematical constraint enforcement
│   └── validation.py             # Validation metrics and reporting
│
├── sources/                      # ⭐ NEW: Research documentation (40+ sources)
│   ├── README.md                 # Research navigation index
│   ├── 00_EXECUTIVE_SUMMARY.md   # Complete overview and priorities
│   ├── 01_vo2max_normative_values.md
│   ├── 02_hormones_normative_values.md
│   ├── 03_hrv_normative_values.md
│   ├── 04_body_composition_anthropometrics.md
│   ├── 05_performance_metrics.md
│   └── 06_training_intensity_distribution.md
│
├── tests/                        # Pytest suite
│   └── test_generation.py        # Comprehensive test cases
│
├── data/                         # Generated data
│   └── synthetic_wellbeing_50.csv
│
├── results/                      # Validation outputs
│   └── validation_report.md
│
└── article/                      # Source paper and Table 1
    ├── 10.3934_aci.2025012-1.pdf
    └── 10.3934_aci.2025012-1.md (OCR)
```

## Quick Start

### Installation

For development (recommended):
```bash
# Install in editable mode - allows scripts to import from src/
pip install -e .

# Or install with visualization dependencies
pip install -e ".[viz]"

# Or install with development dependencies
pip install -e ".[dev]"
```

Or just install dependencies:
```bash
pip install -r requirements.txt
```

### Generate Synthetic Data

```bash
python generation.py --n 50 --seed 42 --out data/synthetic_wellbeing_50.csv --validate
```

**Output**:
- `data/synthetic_wellbeing_50.csv`: 50 synthetic athlete profiles
- Console validation results

### Generate Validation Report

```bash
python scripts/generate_report.py
```

**Output**: `results/validation_report.md` with:
- Statistical similarity (KS tests, moments)
- Biological plausibility checks
- Constraint violations
- Correlation structure analysis

### Generate Visualizations

```bash
python scripts/visualize_data.py
```

**Output**: 9 comprehensive plots in `results/visualizations/`:
- `height_vs_testosterone.png` - Gender-colored scatter plot (males=blue, females=red)
- `distributions.png` - Key variable distributions with means
- `correlation_matrix.png` - Full correlation heatmap
- `performance_relationships.png` - VO2max-Vmax, Weight-1RM, BMI, velocity ordering
- `training_intensity.png` - Low/moderate/high intensity distributions
- `hrv_analysis.png` - Heart rate variability metrics and relationships
- `missingness_patterns.png` - MCAR missingness visualization
- `bmi_analysis.png` - BMI distribution with WHO categories
- `training_analysis.png` - Training volume and experience analysis

### Run Tests

```bash
pytest tests/test_generation.py -v
```

Or use the simpler form:
```bash
python -m pytest tests/test_generation.py -v
```

**Test Coverage**:
- Schema loading and validation
- Generator fitting and reproducibility
- Data type and range constraints
- Biological plausibility (BMI, performance ordering, HRV)
- Missingness mechanisms

## Variable Schema

Based on **Table 1** from the source paper, we model **39 variables** across 3 groups, plus **1 generated variable** (gender):

### Generated Variables (1 variable)
- **gender** ⭐ **NEW**: Binary (0=Female, 1=Male), sampled with 50/50 split for gender-specific biological adjustments

### Subject Characteristics (7 variables)
- Categorical: `strength_group` (1-4), `endurance_group` (1-7)
- Demographics: `age` (20-49), `training_years` (1-30)
- Baseline activity: `training_times_prev_2mo`, `running_km_prev_2mo`
- Anthropometric: `height` (152.5-188 cm)

### Test Result Variables (24 variables)
- Body composition: `weight`, `fat_pct`
- Hormones: `cortisol`, `testosterone` (gender-dependent)
- Strength: `one_rm`, `cmj`
- Aerobic: `vo2max`, `vmax`, `hr_max`, `lamax`, `vant`, `vaert`
- Anaerobic: `mart_vmax`, `mart_la`
- Economy: `r_economy`
- Recovery: `night_hr`, HRV metrics (`sdrr`, `rmssd`, `vlf`, `lf`, `hf`, etc.)

### Training Period Variables (7 variables)
- Duration: `training_period_days` (23-104)
- Volume: `training_avg_h_per_wk`, `training_times_per_wk`, `running_km_per_wk`
- Intensity distribution: `low_intensity_pct`, `moderate_intensity_pct`, `high_intensity_pct` (sum to 100%)

## Key Features

### 1. Mixed Data Type Handling

- **Continuous**: Gaussian/log-normal distributions (VO2max, hormones)
- **Ordinal**: Empirical CDF with Laplace smoothing (group designations)
- **Compositional**: Isometric log-ratio transform (intensity percentages sum to 100)

### 2. Biological Constraints & Realism

| Constraint | Enforcement Method | Layer |
|------------|-------------------|-------|
| **Gender distributions** ⭐ | Percentile mapping to gender-specific ranges | BiologicalRealism |
| **Age-dependent HR max** ⭐ | Tanaka formula: 208 - 0.7×age | BiologicalRealism |
| **Age-dependent VO2max** ⭐ | -0.1 L/min per year after 25 | BiologicalRealism |
| **Hierarchical velocities** ⭐ | VAerT < VAnT < Vmax by construction | BiologicalRealism |
| **Polarized training** ⭐ | Dirichlet distribution (80/20 rule) | BiologicalRealism |
| **BMI ∈ [16, 40]** | Weight adjustment based on height | ConstraintEnforcer |
| **RMSSD ≤ SDRR** | HRV relationship preservation | ConstraintEnforcer |
| **Intensities sum to 100%** | Compositional normalization | ConstraintEnforcer |
| **Positive hormones** | Clipping to minimum values | ConstraintEnforcer |

⭐ = Research-grounded biological realism adjustments (new in v2.0)

### 3. Dependency Preservation

**Key correlations modeled**:
- Anthropometric: height-weight (BMI constraint)
- Performance: VO2max-Vmax, VO2max-VAnT (allometric scaling)
- Strength: 1RM-weight, CMJ-weight (power ratios)
- HRV: RMSSD-SDRR, LF-HF, night HR-RMSSD

**Method**: Gaussian copula with Ledoit-Wolf shrinkage for robust correlation estimation.

### 4. MCAR Missingness

- **Target rate**: 5-10% per variable (uniform sampling)
- **Mechanism**: Post-generation random masking
- **Validation**: Binomial tolerance checks in tests

## Validation Results

From `results/validation_report.md`:

### ✅ Successes

- **BMI Range**: [17.1, 35.9] ✓ All within [16, 40]
- **Performance Ordering**: 0 violations of VAerT < VAnT < Vmax
- **HRV Relationships**: 0 violations of RMSSD ≤ SDRR
- **Intensity Sum**: All samples sum to 100.0%
- **Missingness**: 6.4% overall (target: 5-10%)
- **KS Statistics**: Most variables <0.25 (good fit)

### ⚠️ Known Limitations

1. **Intensity Distribution Ranges**:
   - Compositional encoder generates wider ranges than schema
   - Affects `low_intensity_pct`, `high_intensity_pct`
   - 11 samples below min, 28 above max
   - **Fix**: Tighter copula estimation or post-processing clipping

2. **Small Sample Challenges**:
   - Testosterone KS=0.263 (higher than others)
   - Gender distribution not perfectly balanced
   - **Mitigation**: Bayesian priors, stratified sampling

## CLI Usage

### Basic Generation

```bash
python generation.py --n 50 --seed 42 --out data/output.csv
```

### With Validation

```bash
python generation.py --n 100 --seed 123 --schema schema.json --validate
```

### Custom Schema

```bash
python generation.py --schema custom_schema.json --out custom_data.csv
```

## Testing

### Run All Tests

```bash
pytest tests/ -v
```

Or:
```bash
python -m pytest tests/ -v
```

### Run Specific Test Classes

```bash
pytest tests/test_generation.py::TestBiologicalConstraints -v
```

### Test Coverage

```bash
pytest tests/ --cov=src --cov-report=html
```

## Implementation Details

### Encoder Architecture

```python
class ContinuousEncoder:
    """Transforms continuous variables through CDF → Φ^(-1)"""

    def transform(self, x):
        # Fit parametric distribution (Gaussian/log-normal)
        cdf_vals = distribution.cdf(x)
        # Map to standard normal
        return stats.norm.ppf(cdf_vals)
```

### Constraint Enforcement

```python
class ConstraintEnforcer:
    """Post-generation biological constraint satisfaction"""

    def apply_bmi_constraints(self, data):
        bmi = data['weight'] / (data['height']/100)**2
        # Adjust weight for BMI violations
        data.loc[bmi < 16, 'weight'] = 16 * (height/100)**2
        data.loc[bmi > 40, 'weight'] = 40 * (height/100)**2
```

### Copula Sampling

```python
# Sample from multivariate normal
gaussian_samples = np.random.multivariate_normal(
    mean=np.zeros(n_vars),
    cov=correlation_matrix_shrunk,  # Ledoit-Wolf
    size=n
)

# Transform through marginals
for var, encoder in encoders.items():
    data[var] = encoder.inverse_transform(gaussian_samples[:, i])
```

## Future Enhancements

1. **Improved Compositional Handling**: Tighter constraints for percentage variables
2. **Gender Stratification**: Explicit male/female ratio control
3. **Temporal Modeling**: Extend to multi-time-point generation
4. **Privacy Metrics**: Implement membership inference attacks
5. **Utility Testing**: TSTR-TRTR framework with ML models

## References

- **Source Paper**: Tuomikoski, J., et al. (2025). A variational autoencoder and neural network approach to generating synthetic data in well-being research. *Applied Computing and Intelligence*, 5(2), 191-212. [DOI:10.3934/aci.2025012](https://doi.org/10.3934/aci.2025012)

- **Architecture Guidance**: AI/ML Expert Consultant (Gaussian Copula recommendation for n=50)

- **Copula Theory**: Ledoit & Wolf (2004). Honey, I Shrunk the Sample Covariance Matrix. *Journal of Portfolio Management*.

## License

MIT License - See LICENSE file for details.

## Citation

```bibtex
@software{fitness_synthetic_generator,
  author = {Synthetic Wellbeing Data Generator},
  title = {Gaussian Copula-Based Synthetic Fitness Data Generator},
  year = {2025},
  note = {Based on Tuomikoski et al. (2025)},
  url = {https://github.com/yourusername/vae-gpt}
}
```

## Contact

For questions or issues, please open a GitHub issue.

---

**Status**: ✅ Functional prototype ready for evaluation
**Generated**: 50 samples with 6.4% missingness, biological constraints enforced
**Validation**: Comprehensive report available in `results/validation_report.md`
