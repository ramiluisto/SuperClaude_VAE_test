# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Gaussian Copula-based synthetic data generator** with **research-grounded biological realism** for fitness athlete profiles, based on Tuomikoski et al. (2025). The system generates realistic synthetic wellbeing data preserving biological constraints, multivariate dependencies, and mixed data types while maintaining statistical fidelity.

**Key Innovation**: BiologicalRealism layer applies 40+ peer-reviewed research sources for gender-specific distributions, age dependencies, and hierarchical relationships.

**Note**: This repo was made as a test for the SuperClaude "addon" for Claude. Purely vibe coded, user beware.

## Architecture

### Four-Layer Data Generation Pipeline

1. **Encoding Layer** (`src/encoders.py`):
   - `ContinuousEncoder`: Transforms continuous variables through CDF → Φ⁻¹(x)
   - `OrdinalEncoder`: Handles categorical variables with empirical CDF and Laplace smoothing
   - `CompositionalEncoder`: Transforms percentage data using isometric log-ratio (ILR) for compositional constraints

2. **Copula Layer** (`src/generator.py`):
   - Fits marginal distributions per variable (Gaussian/log-normal/ordinal)
   - Estimates dependency structure using Ledoit-Wolf shrinkage for correlation matrix
   - Samples from multivariate Gaussian in standard normal space
   - Transforms back through inverse marginals

3. **⭐ Biological Realism Layer** (`src/biological_realism.py`):
   - **NEW**: Research-grounded adjustments based on 40+ peer-reviewed sources (see `./sources/`)
   - Gender-specific distributions via percentile mapping (preserves correlations):
     - Testosterone: Males 15-25 nmol/L vs Females 1.0-2.5 nmol/L (10× difference)
     - VO2max, body fat, strength, anthropometrics all gender-adjusted
   - Age-dependent variables:
     - HR max: Tanaka formula (208 - 0.7×age ± 10 bpm)
     - VO2max: -0.1 L/min per year after age 25
     - HRV: -1% per year RMSSD decline
   - Hierarchical relationships:
     - Velocity thresholds derived hierarchically (VAerT < VAnT < Vmax guaranteed)
     - Training intensities: Dirichlet distribution for polarized training (80/20 rule)

4. **Constraint Layer** (`src/constraints.py`):
   - Post-generation enforcement of mathematical constraints:
     - BMI ∈ [16, 40] via weight adjustment
     - HRV relationships: RMSSD ≤ SDRR
     - Intensity sum: low + moderate + high = 100%
   - Applies positive/non-negative constraints

### Key Design Patterns

**Encoder Pattern**: Factory pattern (`create_encoder()`) selects appropriate encoder based on variable type. All encoders implement `fit()`, `transform()`, and `inverse_transform()`.

**Percentile Mapping (BiologicalRealism)**: Critical technique for preserving correlation structure while adjusting distributions:
1. Calculate percentile of copula-generated value in current distribution
2. Map to same percentile in target gender-specific distribution
3. Result: Correlations preserved, distributions adjusted to match research

Example:
```python
# Testosterone adjustment
current_value = row['testosterone']  # e.g., 12.5 nmol/L from copula
percentile = norm.cdf(current_value, mean=10.5, std=8.6)  # e.g., 0.62
if row['gender'] == 1:  # Male
    new_value = lognorm.ppf(percentile, s=0.3, scale=np.exp(2.8))  # ~18 nmol/L
else:  # Female
    new_value = lognorm.ppf(percentile, s=0.4, scale=np.exp(0.4))  # ~1.5 nmol/L
```

**Compositional Data Handling**: Intensity percentages (`low_intensity_pct`, `moderate_intensity_pct`, `high_intensity_pct`) are handled as a single compositional unit using ILR transform, ensuring sum=100% while preserving correlations.

**Constraint Enforcement**: Applied post-generation through iterative correction. BMI violations adjust weight; velocity ordering violations adjust with margins (0.2 km/h); compositional variables renormalize iteratively.

**Missingness Injection**: MCAR (Missing Completely At Random) mechanism applied post-generation, targeting 5-10% per variable through uniform random sampling.

## Common Development Commands

### Generate Synthetic Data
```bash
# Basic generation (50 samples)
python generation.py --n 50 --seed 42 --out data/synthetic_wellbeing_50.csv

# With validation
python generation.py --n 50 --seed 42 --out data/output.csv --validate

# Custom schema
python generation.py --schema custom_schema.json --out output.csv
```

### Run Tests
```bash
# All tests with verbose output
pytest tests/test_generation.py -v

# Or using module syntax
python -m pytest tests/test_generation.py -v

# Specific test class
pytest tests/test_generation.py::TestBiologicalConstraints -v

# Single test
pytest tests/test_generation.py::TestBiologicalConstraints::test_bmi_range -v

# With coverage
pytest tests/ --cov=src --cov-report=html
```

### Generate Reports and Visualizations
```bash
# Generate validation report (outputs to results/validation_report.md)
python scripts/generate_report.py

# Generate visualizations (outputs to results/visualizations/)
python scripts/visualize_data.py
```

### Installation
```bash
# Development mode (allows imports from src/)
pip install -e .

# With visualization dependencies
pip install -e ".[viz]"

# With development dependencies (pytest, coverage)
pip install -e ".[dev]"

# Or just dependencies
pip install -r requirements.txt
```

## Data Schema (`schema.json`)

The schema defines 39 variables across 3 groups, plus 1 generated variable (gender):

- **⭐ Generated Variables** (1 var): `gender` (0=Female, 1=Male) - sampled during generation for biological realism adjustments
- **Subject Characteristics** (7 vars): Demographics, training history, anthropometrics
- **Test Result Variables** (24 vars): Body composition, hormones, strength, aerobic/anaerobic performance, HRV metrics
- **Training Period Variables** (7 vars): Volume, frequency, intensity distribution

Each schema variable specifies:
- `type`: continuous, ordinal
- `range`: [min, max] bounds
- `distribution`: norm (default), lognormal (hormones)
- `constraints`: biological rules (e.g., "positive", "bmi_valid", "vaert < vant < vmax")
- `stats`: mean, std, min, max from source data

**Compositional Variables**: `low_intensity_pct`, `moderate_intensity_pct`, `high_intensity_pct` must sum to 100% and are handled specially through `CompositionalEncoder`.

## Research Documentation (`./sources/`)

The BiologicalRealism layer is grounded in **40+ peer-reviewed research sources** documented in `./sources/`:

- `00_EXECUTIVE_SUMMARY.md` - Complete overview of all realism issues and priorities
- `01_vo2max_normative_values.md` - Gender differences, allometric scaling, age effects (5 sources)
- `02_hormones_normative_values.md` - Testosterone/cortisol by gender (5 sources)
- `03_hrv_normative_values.md` - RMSSD, SDRR, frequency domain metrics (5 sources)
- `04_body_composition_anthropometrics.md` - Fat%, BMI, FFMI (5 sources)
- `05_performance_metrics.md` - CMJ, 1RM, HR max, velocity thresholds (13 sources)
- `06_training_intensity_distribution.md` - 80/20 polarized model (5 sources)
- `QUICK_REFERENCE.md` - Fast lookup tables and implementation checklists
- `README.md` - Navigation index and research methodology

**Key Research Findings Applied**:
- Gender creates bimodal distributions requiring mixture models
- VO2max allometric scaling: VO2max ∝ weight^0.75
- Polarized training: 80% low intensity, ~15% high intensity (Seiler, 2010)
- Age effects: HR max declines ~0.7 bpm/year, VO2max ~0.1 L/min/year
- Tanaka formula more accurate than 220-age for HR max prediction

## Critical Implementation Details

### Correlation Matrix Estimation

The generator uses **Ledoit-Wolf shrinkage** (`sklearn.covariance.ledoit_wolf`) to stabilize correlation estimation from small samples (n=50 with ~750 parameters in VAE would overfit). After shrinkage:
1. Convert covariance to correlation
2. Ensure positive definiteness via eigenvalue clipping (min 1e-6)
3. Re-normalize to correlation matrix

**Location**: `src/generator.py:86-106`

### Constraint Satisfaction Strategy

Constraints are applied **iteratively** after generation:
1. Range clipping (all variables)
2. BMI correction (adjust weight for BMI ∈ [16, 40])
3. Performance ordering (VAerT, VAnT, Vmax with 0.2 km/h margins)
4. HRV relationships (RMSSD ≤ SDRR)
5. Intensity normalization (up to 5 iterations with clipping + renormalization)

**Known Limitation**: Compositional variables can violate schema ranges by ~10% due to mathematical impossibility of satisfying both sum=100% and strict individual ranges. Tests allow 10% tolerance for these variables.

**Location**: `src/constraints.py:16-173`

### Reproducibility

Reproducibility is **guaranteed** by:
- Seeding `np.random.seed()` before generation
- Seeding mock data generation during fit (seed=12345)
- Using same seed produces identical results across runs

**Tests**: `TestReproducibility` class validates determinism across entire pipeline.

## Testing Strategy

### Test Organization

- `TestSchemaLoading`: Schema file validity
- `TestGeneratorFitting`: Encoder fitting, correlation estimation
- `TestSyntheticDataGeneration`: Shape, columns, reproducibility
- `TestDataTypes`: Variable types and ranges (with compositional tolerance)
- `TestBiologicalConstraints`: BMI, performance ordering, HRV, intensities
- `TestMissingness`: MCAR mechanism, target rates
- `TestValidation`: Validator functionality
- `TestConstraintEnforcer`: Individual constraint methods
- `TestReproducibility`: Seed determinism

### Key Test Patterns

**Compositional Tolerance**: Tests for intensity percentages allow 10% tolerance beyond schema ranges due to sum=100% constraint (see `test_variable_ranges` at line 158).

**Eigenvalue Tolerance**: Correlation matrix positive definiteness test allows small numerical error (-1e-10) due to floating-point precision (line 96).

**Missingness Tolerance**: Overall missingness rate test allows [5%, 15%] instead of strict [5%, 10%] due to binomial sampling variability (line 312).

## File Structure Conventions

- **Source code**: `src/` - Core implementation modules
- **Tests**: `tests/` - Pytest test suite
- **Scripts**: `scripts/` - Utility scripts for reports and visualization
- **Data**: `data/` - Generated synthetic datasets
- **Results**: `results/` - Validation reports and visualizations
- **Article**: `article/` - Source paper and Table 1 reference

## Dependencies

**Core**: numpy, pandas, scipy, scikit-learn, click
**Visualization** (optional): matplotlib, seaborn
**Development** (optional): pytest, pytest-cov

All managed through `pyproject.toml` with optional dependency groups `[viz]` and `[dev]`.

## Known Issues and Limitations

1. **Compositional Range Violations**: Intensity percentages can exceed schema ranges by ~10% due to compositional constraint (sum=100%) conflicting with individual bounds. This is mathematically unavoidable and tests accommodate it.

2. **Small Sample Challenges**: With n=50, some variables show higher KS statistics (e.g., testosterone=0.263). Ledoit-Wolf shrinkage mitigates but doesn't eliminate.

3. **Gender Stratification**: No explicit male/female ratio control. Testosterone ranges suggest gender but it's not a direct variable.

## When Modifying Code

- **Adding Variables**: Update `schema.json`, ensure type/range/constraints specified
- **New Constraints**: Add method to `ConstraintEnforcer`, call in `apply_constraints()`
- **New Encoders**: Inherit from `VariableEncoder`, implement fit/transform/inverse_transform
- **Changing Correlation**: Modify Ledoit-Wolf shrinkage in `FitnessDataGenerator.fit()`
- **Validation**: Always run full test suite; check compositional variables carefully
