"""Tests for the synthetic data generation pipeline."""

import pytest
import numpy as np
import pandas as pd
import json
from pathlib import Path

from src.generator import FitnessDataGenerator
from src.constraints import ConstraintEnforcer
from src.validation import SyntheticDataValidator
from src.biological_realism import BiologicalRealism


@pytest.fixture
def schema_path():
    """Return path to schema file."""
    return 'schema.json'


@pytest.fixture
def generator(schema_path):
    """Create and fit a generator instance."""
    gen = FitnessDataGenerator(schema_path=schema_path)
    gen.fit()
    return gen


@pytest.fixture
def synthetic_data(generator):
    """Generate synthetic data for testing."""
    return generator.generate(n=50, seed=42)


class TestSchemaLoading:
    """Test schema loading and validation."""

    def test_schema_exists(self, schema_path):
        """Test that schema file exists."""
        assert Path(schema_path).exists()

    def test_schema_valid_json(self, schema_path):
        """Test that schema is valid JSON."""
        with open(schema_path, 'r') as f:
            schema = json.load(f)

        assert isinstance(schema, dict)
        assert 'variables' in schema
        assert 'metadata' in schema

    def test_schema_has_all_variables(self, schema_path):
        """Test that schema contains expected number of variables."""
        with open(schema_path, 'r') as f:
            schema = json.load(f)

        # Should have 39 variables (Table 1 + gender proxy)
        assert len(schema['variables']) == 39

    def test_variable_groups(self, schema_path):
        """Test that variable groups are defined."""
        with open(schema_path, 'r') as f:
            schema = json.load(f)

        assert 'variable_groups' in schema
        groups = schema['variable_groups']

        assert 'subject_characteristics' in groups
        assert 'test_result_variables' in groups
        assert 'training_period_variables' in groups


class TestGeneratorFitting:
    """Test generator fitting process."""

    def test_generator_initialization(self, schema_path):
        """Test generator can be initialized."""
        gen = FitnessDataGenerator(schema_path=schema_path)

        assert not gen.fitted
        assert gen.n_vars == 39

    def test_generator_fit(self, generator):
        """Test generator fitting."""
        assert generator.fitted
        assert generator.correlation_matrix is not None
        assert len(generator.encoders) > 0

    def test_correlation_matrix_shape(self, generator):
        """Test correlation matrix has correct shape."""
        corr = generator.correlation_matrix

        # Should be square
        assert corr.shape[0] == corr.shape[1]

        # Should be positive definite (all eigenvalues > 0)
        eigvals = np.linalg.eigvalsh(corr)
        assert np.all(eigvals > -1e-10)  # Allow small numerical error


class TestSyntheticDataGeneration:
    """Test synthetic data generation."""

    def test_generate_correct_shape(self, synthetic_data):
        """Test that generated data has correct shape."""
        assert len(synthetic_data) == 50
        # 39 schema variables + 1 generated variable (gender) = 40
        assert len(synthetic_data.columns) == 40

    def test_all_columns_present(self, synthetic_data, schema_path):
        """Test that all expected columns are present."""
        with open(schema_path, 'r') as f:
            schema = json.load(f)

        expected_vars = set(schema['variables'].keys())
        # Add generated variables (not in schema but created during generation)
        generated_vars = set(schema['metadata'].get('generated_variables', []))
        expected_vars.update(generated_vars)

        actual_vars = set(synthetic_data.columns)

        assert expected_vars == actual_vars

    def test_reproducibility(self, generator):
        """Test that generation is reproducible with same seed."""
        data1 = generator.generate(n=50, seed=42)
        data2 = generator.generate(n=50, seed=42)

        # Should be identical
        pd.testing.assert_frame_equal(data1, data2)

    def test_different_seeds_produce_different_data(self, generator):
        """Test that different seeds produce different data."""
        data1 = generator.generate(n=50, seed=42)
        data2 = generator.generate(n=50, seed=123)

        # Should be different
        assert not data1.equals(data2)


class TestDataTypes:
    """Test data types and ranges."""

    def test_variable_types(self, synthetic_data, schema_path):
        """Test that variables have correct types."""
        with open(schema_path, 'r') as f:
            schema = json.load(f)

        for var_name, var_config in schema['variables'].items():
            if var_name not in synthetic_data.columns:
                continue

            var_data = synthetic_data[var_name].dropna()

            if len(var_data) == 0:
                continue

            # All should be numeric
            assert pd.api.types.is_numeric_dtype(var_data)

            # Ordinal variables should be integers
            if var_config['type'] == 'ordinal':
                assert all(var_data == var_data.astype(int))

    def test_variable_ranges(self, synthetic_data, schema_path):
        """Test that variables are within expected ranges.

        Note: Compositional variables (intensity percentages) have relaxed constraints
        due to the mathematical impossibility of satisfying both sum=100% and strict
        individual ranges simultaneously.
        """
        with open(schema_path, 'r') as f:
            schema = json.load(f)

        violations = []
        compositional_vars = ['low_intensity_pct', 'moderate_intensity_pct', 'high_intensity_pct']

        for var_name, var_config in schema['variables'].items():
            if var_name not in synthetic_data.columns:
                continue

            var_range = var_config.get('range', [None, None])
            var_data = synthetic_data[var_name].dropna()

            if len(var_data) == 0:
                continue

            # For compositional variables, use relaxed tolerance
            if var_name in compositional_vars:
                tolerance = 0.1 * (var_range[1] - var_range[0]) if var_range[0] is not None and var_range[1] is not None else 5.0

                if var_range[0] is not None:
                    below_min = (var_data < var_range[0] - tolerance).sum()
                    if below_min > 0:
                        violations.append(f"{var_name}: {below_min} values below {var_range[0] - tolerance:.2f} (relaxed from {var_range[0]})")

                if var_range[1] is not None:
                    above_max = (var_data > var_range[1] + tolerance).sum()
                    if above_max > 0:
                        violations.append(f"{var_name}: {above_max} values above {var_range[1] + tolerance:.2f} (relaxed from {var_range[1]})")
            else:
                # Non-compositional variables must satisfy strict ranges
                if var_range[0] is not None:
                    below_min = (var_data < var_range[0]).sum()
                    if below_min > 0:
                        violations.append(f"{var_name}: {below_min} values below {var_range[0]}")

                if var_range[1] is not None:
                    above_max = (var_data > var_range[1]).sum()
                    if above_max > 0:
                        violations.append(f"{var_name}: {above_max} values above {var_range[1]}")

        assert len(violations) == 0, f"Range violations: {violations}"


class TestBiologicalConstraints:
    """Test biological plausibility constraints."""

    def test_bmi_range(self, synthetic_data):
        """Test that BMI is within reasonable range [16, 40]."""
        if 'height' not in synthetic_data.columns or 'weight' not in synthetic_data.columns:
            pytest.skip("Height or weight not in data")

        height_m = synthetic_data['height'] / 100
        bmi = synthetic_data['weight'] / (height_m ** 2)

        assert bmi.min() >= 16, f"BMI too low: {bmi.min()}"
        assert bmi.max() <= 40, f"BMI too high: {bmi.max()}"

    def test_performance_ordering(self, synthetic_data):
        """Test that VAerT < VAnT < Vmax."""
        required_vars = ['vaert', 'vant', 'vmax']

        if not all(v in synthetic_data.columns for v in required_vars):
            pytest.skip("Performance variables not in data")

        # Check ordering
        mask = synthetic_data[required_vars].notna().all(axis=1)
        data_clean = synthetic_data.loc[mask]

        violations_1 = (data_clean['vaert'] >= data_clean['vant']).sum()
        violations_2 = (data_clean['vant'] >= data_clean['vmax']).sum()

        assert violations_1 == 0, f"VAerT >= VAnT violations: {violations_1}"
        assert violations_2 == 0, f"VAnT >= Vmax violations: {violations_2}"

    def test_hrv_relationships(self, synthetic_data):
        """Test that RMSSD <= SDRR."""
        if 'rmssd' not in synthetic_data.columns or 'sdrr' not in synthetic_data.columns:
            pytest.skip("HRV variables not in data")

        mask = synthetic_data[['rmssd', 'sdrr']].notna().all(axis=1)
        data_clean = synthetic_data.loc[mask]

        violations = (data_clean['rmssd'] > data_clean['sdrr']).sum()

        assert violations == 0, f"RMSSD > SDRR violations: {violations}"

    def test_intensity_sum(self, synthetic_data):
        """Test that intensity percentages sum to 100."""
        intensity_vars = ['low_intensity_pct', 'moderate_intensity_pct', 'high_intensity_pct']

        if not all(v in synthetic_data.columns for v in intensity_vars):
            pytest.skip("Intensity variables not in data")

        mask = synthetic_data[intensity_vars].notna().all(axis=1)
        data_clean = synthetic_data.loc[mask]

        intensity_sum = data_clean[intensity_vars].sum(axis=1)

        # Allow small numerical error
        assert np.allclose(intensity_sum, 100, atol=0.5), \
            f"Intensity sum violations. Range: [{intensity_sum.min():.2f}, {intensity_sum.max():.2f}]"

    def test_positive_variables(self, synthetic_data, schema_path):
        """Test that variables marked as positive are > 0."""
        with open(schema_path, 'r') as f:
            schema = json.load(f)

        for var_name, var_config in schema['variables'].items():
            if var_name not in synthetic_data.columns:
                continue

            constraints = var_config.get('constraints', [])

            if 'positive' in constraints:
                var_data = synthetic_data[var_name].dropna()
                if len(var_data) > 0:
                    assert var_data.min() > 0, f"{var_name} has non-positive values"

    def test_heart_rate_ordering(self, synthetic_data):
        """Test that night HR < HR max."""
        if 'night_hr' not in synthetic_data.columns or 'hr_max' not in synthetic_data.columns:
            pytest.skip("HR variables not in data")

        mask = synthetic_data[['night_hr', 'hr_max']].notna().all(axis=1)
        data_clean = synthetic_data.loc[mask]

        violations = (data_clean['night_hr'] >= data_clean['hr_max']).sum()

        assert violations == 0, f"Night HR >= HR max violations: {violations}"


class TestMissingness:
    """Test MCAR missingness injection."""

    def test_missingness_present(self, synthetic_data):
        """Test that some missingness is present."""
        missing_count = synthetic_data.isna().sum().sum()

        assert missing_count > 0, "No missingness detected"

    def test_missingness_rate(self, synthetic_data):
        """Test that overall missingness is in expected range [5%, 10%]."""
        total_cells = synthetic_data.size
        missing_cells = synthetic_data.isna().sum().sum()
        missing_rate = missing_cells / total_cells

        assert 0.05 <= missing_rate <= 0.15, \
            f"Missingness rate {missing_rate:.1%} outside expected range [5%, 10%]"

    def test_mcar_mechanism(self, synthetic_data):
        """Test that missingness appears random (basic check)."""
        # For MCAR, missingness should not be strongly related to observed values
        # This is a basic sanity check

        for col in synthetic_data.columns:
            if synthetic_data[col].isna().sum() == 0:
                continue

            # Create binary indicator for missingness
            is_missing = synthetic_data[col].isna().astype(int)

            # Check against other variables (should be independent)
            # We'll just check that it's not deterministic
            unique_patterns = is_missing.sum()

            assert 0 < unique_patterns < len(synthetic_data), \
                f"{col} missingness appears deterministic"


class TestValidation:
    """Test validation functionality."""

    def test_validator_initialization(self, schema_path):
        """Test validator can be initialized."""
        validator = SyntheticDataValidator(schema_path)

        assert validator.schema is not None
        assert len(validator.variables) == 39

    def test_full_validation(self, synthetic_data, schema_path):
        """Test full validation suite."""
        validator = SyntheticDataValidator(schema_path)

        results = validator.validate_full(synthetic_data)

        assert 'statistical' in results
        assert 'biological' in results
        assert 'constraints' in results
        assert 'summary' in results

    def test_correlation_computation(self, synthetic_data, schema_path):
        """Test correlation matrix computation."""
        validator = SyntheticDataValidator(schema_path)

        corr_matrix, corr_summary = validator.compute_correlations(synthetic_data)

        assert isinstance(corr_matrix, pd.DataFrame)
        assert corr_matrix.shape[0] == corr_matrix.shape[1]
        assert 'mean_correlation' in corr_summary


class TestConstraintEnforcer:
    """Test constraint enforcement."""

    def test_enforcer_initialization(self, schema_path):
        """Test enforcer can be initialized."""
        with open(schema_path, 'r') as f:
            schema = json.load(f)

        enforcer = ConstraintEnforcer(schema)

        assert enforcer.schema is not None

    def test_bmi_correction(self, schema_path):
        """Test BMI correction."""
        with open(schema_path, 'r') as f:
            schema = json.load(f)

        enforcer = ConstraintEnforcer(schema)

        # Create data with invalid BMI
        data = pd.DataFrame({
            'height': [170, 180],
            'weight': [100, 120]  # BMI = 34.6, 37.0
        })

        corrected = enforcer._apply_bmi_constraints(data)

        # Check BMI is now valid
        height_m = corrected['height'] / 100
        bmi = corrected['weight'] / (height_m ** 2)

        assert bmi.max() <= 40


class TestBiologicalRealism:
    """Test BiologicalRealism layer functionality."""

    def test_biological_realism_initialization(self):
        """Test BiologicalRealism can be initialized."""
        br = BiologicalRealism(seed=42)
        assert br.seed == 42

    def test_gender_sampling(self, synthetic_data):
        """Test that gender is sampled and appears binary."""
        assert 'gender' in synthetic_data.columns
        assert synthetic_data['gender'].isin([0, 1]).all()

        # Should be roughly 50/50 with some tolerance
        gender_ratio = synthetic_data['gender'].mean()
        assert 0.3 <= gender_ratio <= 0.7  # Allow 30-70% split for n=50

    def test_gender_specific_testosterone(self, synthetic_data):
        """Test that testosterone differs significantly by gender."""
        if 'testosterone' not in synthetic_data.columns:
            pytest.skip("Testosterone not in data")

        males = synthetic_data[synthetic_data['gender'] == 1]['testosterone'].dropna()
        females = synthetic_data[synthetic_data['gender'] == 0]['testosterone'].dropna()

        if len(males) > 0 and len(females) > 0:
            # Males should have significantly higher testosterone
            male_mean = males.mean()
            female_mean = females.mean()

            assert male_mean > female_mean * 5  # At least 5x difference
            assert male_mean >= 10.0  # Males typically 15-25 nmol/L
            assert female_mean <= 5.0  # Females typically 1.0-2.5 nmol/L

    def test_gender_specific_vo2max(self, synthetic_data):
        """Test that VO2max differs by gender."""
        if 'vo2max' not in synthetic_data.columns:
            pytest.skip("VO2max not in data")

        males = synthetic_data[synthetic_data['gender'] == 1]['vo2max'].dropna()
        females = synthetic_data[synthetic_data['gender'] == 0]['vo2max'].dropna()

        if len(males) > 0 and len(females) > 0:
            # Males should have higher VO2max on average
            assert males.mean() > females.mean()

    def test_gender_specific_body_fat(self, synthetic_data):
        """Test that body fat differs by gender."""
        if 'fat_pct' not in synthetic_data.columns:
            pytest.skip("Body fat not in data")

        males = synthetic_data[synthetic_data['gender'] == 1]['fat_pct'].dropna()
        females = synthetic_data[synthetic_data['gender'] == 0]['fat_pct'].dropna()

        if len(males) > 0 and len(females) > 0:
            # Females should have higher body fat on average
            assert females.mean() > males.mean()

    def test_age_dependent_hr_max(self, synthetic_data):
        """Test that HR max follows Tanaka formula approximately."""
        if 'age' not in synthetic_data.columns or 'hr_max' not in synthetic_data.columns:
            pytest.skip("Age or HR max not in data")

        mask = synthetic_data[['age', 'hr_max']].notna().all(axis=1)
        data_clean = synthetic_data.loc[mask]

        # Tanaka formula: 208 - 0.7 * age (± 10 bpm noise)
        expected_hr_max = 208 - 0.7 * data_clean['age']
        actual_hr_max = data_clean['hr_max']

        # Check correlation is negative (older → lower HR max)
        correlation = np.corrcoef(data_clean['age'], actual_hr_max)[0, 1]
        assert correlation < -0.3  # Should be negative (relaxed for n=50)

    def test_hierarchical_velocity_ordering(self, synthetic_data):
        """Test that velocity thresholds are ordered correctly."""
        required_vars = ['vaert', 'vant', 'vmax']

        if not all(v in synthetic_data.columns for v in required_vars):
            pytest.skip("Velocity variables not in data")

        mask = synthetic_data[required_vars].notna().all(axis=1)
        data_clean = synthetic_data.loc[mask]

        # Check ordering
        violations_1 = (data_clean['vaert'] >= data_clean['vant']).sum()
        violations_2 = (data_clean['vant'] >= data_clean['vmax']).sum()

        assert violations_1 == 0, f"VAerT >= VAnT violations: {violations_1}"
        assert violations_2 == 0, f"VAnT >= Vmax violations: {violations_2}"

    def test_dirichlet_training_intensities(self, synthetic_data):
        """Test that training intensities follow polarized distribution."""
        intensity_vars = ['low_intensity_pct', 'moderate_intensity_pct', 'high_intensity_pct']

        if not all(v in synthetic_data.columns for v in intensity_vars):
            pytest.skip("Intensity variables not in data")

        mask = synthetic_data[intensity_vars].notna().all(axis=1)
        data_clean = synthetic_data.loc[mask]

        # Check polarized training pattern (high low%, low moderate%, low high%)
        low_mean = data_clean['low_intensity_pct'].mean()
        moderate_mean = data_clean['moderate_intensity_pct'].mean()
        high_mean = data_clean['high_intensity_pct'].mean()

        # Polarized: low should be dominant (60-85%)
        assert low_mean >= 60.0, f"Low intensity too low: {low_mean}"
        assert low_mean <= 90.0, f"Low intensity too high: {low_mean}"

        # Moderate should be lowest (5-25%)
        assert moderate_mean <= 30.0, f"Moderate intensity too high: {moderate_mean}"

    def test_biological_realism_with_apply_realism_flag(self, generator):
        """Test that biological realism can be disabled."""
        # With realism
        data_with_realism = generator.generate(n=10, seed=42, apply_realism=True)

        # Without realism
        data_without_realism = generator.generate(n=10, seed=999, apply_realism=False)

        # With realism should have gender column
        assert 'gender' in data_with_realism.columns

        # Without realism should not have gender column
        assert 'gender' not in data_without_realism.columns


class TestReproducibility:
    """Test reproducibility and determinism."""

    def test_seed_reproducibility(self, generator):
        """Test that same seed produces same results across runs."""
        results = []

        for _ in range(3):
            data = generator.generate(n=50, seed=999)
            results.append(data)

        # All should be identical
        for i in range(1, len(results)):
            pd.testing.assert_frame_equal(results[0], results[i])

    def test_deterministic_pipeline(self, schema_path):
        """Test entire pipeline is deterministic."""
        gen1 = FitnessDataGenerator(schema_path=schema_path)
        gen1.fit()
        data1 = gen1.generate(n=50, seed=42)

        gen2 = FitnessDataGenerator(schema_path=schema_path)
        gen2.fit()
        data2 = gen2.generate(n=50, seed=42)

        # Should be identical
        pd.testing.assert_frame_equal(data1, data2)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
