"""
Biological Realism Layer for Fitness Data Generation

This module applies research-grounded adjustments to synthetic data to ensure
biological realism across gender-specific distributions, age dependencies,
hierarchical relationships, and training intensity patterns.

Based on research findings from 40+ peer-reviewed sources documented in ./sources/
"""

import numpy as np
import pandas as pd
from scipy.stats import norm, lognorm
from typing import Optional


class BiologicalRealism:
    """
    Applies biological realism adjustments to synthetic fitness data.

    This class transforms copula-generated data to match realistic distributions
    from sports science research while preserving correlation structure through
    percentile mapping.

    Key Adjustments:
    1. Gender-specific distributions (testosterone, VO2max, body fat)
    2. Age-dependent variables (HR max, VO2max, HRV)
    3. Hierarchical relationships (velocity thresholds)
    4. Training intensity polarization (Dirichlet distribution)
    """

    def __init__(self, seed: Optional[int] = None):
        """
        Initialize the biological realism adjuster.

        Args:
            seed: Random seed for reproducibility
        """
        self.seed = seed
        if seed is not None:
            np.random.seed(seed)

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Apply all biological realism adjustments to the dataset.

        Args:
            df: DataFrame with copula-generated synthetic data

        Returns:
            DataFrame with biologically realistic adjustments applied
        """
        df = df.copy()

        # Step 1: Sample gender (50/50 split)
        df = self._sample_gender(df)

        # Step 2: Apply gender-specific adjustments
        df = self._adjust_testosterone(df)
        df = self._adjust_vo2max(df)
        df = self._adjust_body_fat(df)
        df = self._adjust_strength_metrics(df)
        df = self._adjust_anthropometrics(df)

        # Step 3: Apply age-dependent adjustments
        df = self._adjust_hr_max(df)
        df = self._adjust_vo2max_age_effect(df)
        df = self._adjust_hrv_age_effect(df)

        # Step 4: Fix hierarchical relationships
        df = self._derive_velocity_thresholds(df)

        # Step 5: Replace training intensities with Dirichlet
        df = self._sample_intensities_dirichlet(df)

        return df

    def _sample_gender(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Sample gender as binary variable (0=Female, 1=Male) with 50/50 split.

        Args:
            df: Input DataFrame

        Returns:
            DataFrame with 'gender' column added
        """
        n = len(df)
        df['gender'] = np.random.binomial(1, 0.5, n)
        return df

    def _adjust_testosterone(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Adjust testosterone to gender-specific log-normal distributions.

        Current schema: mean=10.5, std=8.6 nmol/L (unrealistic mixed distribution)
        Target: Males 15-25 nmol/L (mean~18), Females 1.0-2.5 nmol/L (mean~1.5)

        Uses percentile mapping to preserve correlation structure.

        Source: sources/02_hormones_normative_values.md
        """
        # Current distribution parameters (from schema)
        current_mean = 10.5
        current_std = 8.6

        # Gender-specific log-normal parameters
        # Males: lognormal with mean_log=2.8, sigma=0.3 → median ~16.4 nmol/L
        # Females: lognormal with mean_log=0.4, sigma=0.4 → median ~1.5 nmol/L
        male_params = {'s': 0.3, 'scale': np.exp(2.8)}
        female_params = {'s': 0.4, 'scale': np.exp(0.4)}

        for idx, row in df.iterrows():
            current_value = row['testosterone']

            # Calculate percentile in current normal distribution
            percentile = norm.cdf(current_value, current_mean, current_std)

            # Clip to avoid extreme percentiles
            percentile = np.clip(percentile, 0.01, 0.99)

            # Map to gender-specific log-normal distribution
            if row['gender'] == 1:  # Male
                new_value = lognorm.ppf(percentile, **male_params)
            else:  # Female
                new_value = lognorm.ppf(percentile, **female_params)

            df.loc[idx, 'testosterone'] = new_value

        return df

    def _adjust_vo2max(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Adjust VO2max to gender-specific distributions.

        Target: Males 3.0-5.5 L/min, Females 2.0-4.0 L/min (absolute VO2max)

        Uses percentile mapping to preserve correlation structure.
        Age effect applied separately in _adjust_vo2max_age_effect().

        Source: sources/01_vo2max_normative_values.md
        """
        # Current distribution from schema (absolute VO2max in L/min)
        current_mean = 3.570
        current_std = 0.702

        # Gender-specific parameters for absolute VO2max (L/min)
        # Males: mean ~4.0 L/min, Females: mean ~3.0 L/min
        male_mean, male_std = 4.0, 0.7
        female_mean, female_std = 3.0, 0.5

        for idx, row in df.iterrows():
            current_value = row['vo2max']

            # Calculate percentile in current distribution
            percentile = norm.cdf(current_value, current_mean, current_std)
            percentile = np.clip(percentile, 0.01, 0.99)

            # Map to gender-specific distribution
            if row['gender'] == 1:  # Male
                new_value = norm.ppf(percentile, male_mean, male_std)
            else:  # Female
                new_value = norm.ppf(percentile, female_mean, female_std)

            df.loc[idx, 'vo2max'] = new_value

        return df

    def _adjust_body_fat(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Adjust body fat percentage to gender-specific ranges.

        Current: 5.2-38.0% (too wide, includes sedentary)
        Target: Males 7-20% (mean 12), Females 13-28% (mean 18)

        Source: sources/04_body_composition_anthropometrics.md
        """
        # Current distribution parameters
        current_mean = 19.3
        current_std = 6.3

        # Gender-specific parameters
        male_mean, male_std = 12, 3
        female_mean, female_std = 18, 3.5

        for idx, row in df.iterrows():
            current_value = row['fat_pct']

            # Calculate percentile
            percentile = norm.cdf(current_value, current_mean, current_std)
            percentile = np.clip(percentile, 0.01, 0.99)

            # Map to gender-specific distribution
            if row['gender'] == 1:  # Male
                new_value = norm.ppf(percentile, male_mean, male_std)
            else:  # Female
                new_value = norm.ppf(percentile, female_mean, female_std)

            df.loc[idx, 'fat_pct'] = new_value

        return df

    def _adjust_strength_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Adjust strength metrics (CMJ, 1RM) to gender-specific distributions.

        CMJ: Males 25-55 cm (mean 35), Females 18-45 cm (mean 27)
        1RM: Apply gender-specific bodyweight ratios

        Source: sources/05_performance_metrics.md
        """
        # CMJ adjustment
        cmj_current_mean, cmj_current_std = 27.2, 6.4
        cmj_male_mean, cmj_male_std = 35, 8
        cmj_female_mean, cmj_female_std = 27, 7

        for idx, row in df.iterrows():
            # CMJ
            current_cmj = row['cmj']
            percentile = norm.cdf(current_cmj, cmj_current_mean, cmj_current_std)
            percentile = np.clip(percentile, 0.01, 0.99)

            if row['gender'] == 1:  # Male
                new_cmj = norm.ppf(percentile, cmj_male_mean, cmj_male_std)
            else:  # Female
                new_cmj = norm.ppf(percentile, cmj_female_mean, cmj_female_std)

            df.loc[idx, 'cmj'] = new_cmj

            # 1RM: Derive from bodyweight with gender-specific ratios
            # Males: 1.8-2.8x bodyweight, Females: 1.3-2.0x bodyweight
            weight = row['weight']

            if row['gender'] == 1:  # Male
                ratio = np.random.uniform(1.8, 2.8)
            else:  # Female
                ratio = np.random.uniform(1.3, 2.0)

            df.loc[idx, 'one_rm'] = weight * ratio

        return df

    def _adjust_anthropometrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Adjust height and weight to gender-specific distributions.

        Height: Males 165-195 cm (mean 178), Females 150-180 cm (mean 165)
        Weight: Derived from height and body fat percentage

        Source: sources/04_body_composition_anthropometrics.md
        """
        # Height adjustment
        height_current_mean, height_current_std = 173.1, 8.2
        height_male_mean, height_male_std = 178, 8
        height_female_mean, height_female_std = 165, 7

        for idx, row in df.iterrows():
            # Adjust height
            current_height = row['height']
            percentile = norm.cdf(current_height, height_current_mean, height_current_std)
            percentile = np.clip(percentile, 0.01, 0.99)

            if row['gender'] == 1:  # Male
                new_height = norm.ppf(percentile, height_male_mean, height_male_std)
            else:  # Female
                new_height = norm.ppf(percentile, height_female_mean, height_female_std)

            df.loc[idx, 'height'] = new_height

            # Weight: Keep current weight but ensure BMI is reasonable
            # Constraint enforcement will handle BMI validation

        return df

    def _adjust_hr_max(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Adjust maximum heart rate using age-dependent Tanaka formula.

        Formula: HR_max = 208 - 0.7 × age ± 10 bpm

        Source: sources/05_performance_metrics.md (Tanaka et al. 2001)
        """
        for idx, row in df.iterrows():
            age = row['age']
            # Tanaka formula with normal noise
            hr_max = 208 - 0.7 * age + np.random.normal(0, 10)
            df.loc[idx, 'hr_max'] = hr_max

        return df

    def _adjust_vo2max_age_effect(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Apply age-related decline to VO2max.

        Decline: ~0.1 L/min per year after age 25 (approximately 5% per decade)

        Source: sources/01_vo2max_normative_values.md
        """
        for idx, row in df.iterrows():
            age = row['age']
            current_vo2max = row['vo2max']

            # Apply age decline (baseline at age 25)
            # ~0.1 L/min per year = ~0.5% per year for typical athlete
            age_adjustment = -0.1 * (age - 25)
            df.loc[idx, 'vo2max'] = current_vo2max + age_adjustment

        return df

    def _adjust_hrv_age_effect(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Apply age-related decline to HRV (RMSSD).

        Decline: ~1% per year after age 25

        Source: sources/03_hrv_normative_values.md
        """
        for idx, row in df.iterrows():
            age = row['age']
            current_rmssd = row['rmssd']

            # Apply age decline as multiplicative factor
            age_factor = 1 - 0.01 * (age - 25)
            df.loc[idx, 'rmssd'] = current_rmssd * age_factor

        return df

    def _derive_velocity_thresholds(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Derive velocity thresholds hierarchically to ensure ordering.

        Ensures: VAerT < VAnT < Vmax by construction

        Strategy:
        - Keep Vmax from copula
        - VAnT = Vmax × uniform(0.75, 0.88)
        - VAerT = VAnT × uniform(0.85, 0.95)

        Source: sources/05_performance_metrics.md
        """
        for idx, row in df.iterrows():
            vmax = row['vmax']

            # Derive VAnT as 75-88% of Vmax
            vant = vmax * np.random.uniform(0.75, 0.88)

            # Derive VAerT as 85-95% of VAnT
            vaert = vant * np.random.uniform(0.85, 0.95)

            df.loc[idx, 'vant'] = vant
            df.loc[idx, 'vaert'] = vaert

        return df

    def _sample_intensities_dirichlet(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Sample training intensities from Dirichlet distribution.

        Replaces independent sampling + normalization with compositional distribution.
        Ensures natural sum=100% and realistic polarized training patterns.

        Alpha parameters depend on training volume:
        - High volume (>8 h/week): [25, 3, 5] → ~80% low, ~10% moderate, ~10% high
        - Low volume (≤8 h/week): [15, 5, 4] → ~70% low, ~17% moderate, ~13% high

        Source: sources/06_training_intensity_distribution.md
        """
        for idx, row in df.iterrows():
            training_volume = row['training_avg_h_per_wk']

            # Select alpha parameters based on training volume
            if training_volume > 8:
                # More polarized for high volume
                alpha = [25, 3, 5]
            else:
                # Less polarized for lower volume
                alpha = [15, 5, 4]

            # Sample from Dirichlet and scale to percentages
            intensities = np.random.dirichlet(alpha) * 100

            df.loc[idx, 'low_intensity_pct'] = intensities[0]
            df.loc[idx, 'moderate_intensity_pct'] = intensities[1]
            df.loc[idx, 'high_intensity_pct'] = intensities[2]

        return df
