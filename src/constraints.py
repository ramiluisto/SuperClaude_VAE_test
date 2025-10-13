"""Biological and logical constraints for synthetic data."""

import numpy as np
import pandas as pd
from typing import Dict, Any


class ConstraintEnforcer:
    """Enforces biological and logical constraints on synthetic data."""

    def __init__(self, schema: Dict[str, Any]):
        self.schema = schema
        self.variables = schema['variables']
        self.dependencies = schema['dependencies']

    def apply_constraints(self, data: pd.DataFrame) -> pd.DataFrame:
        """Apply all constraints to data."""
        data = data.copy()

        # Apply individual variable constraints
        data = self._apply_range_constraints(data)
        data = self._apply_bmi_constraints(data)
        data = self._apply_performance_ordering(data)
        data = self._apply_hrv_relationships(data)
        data = self._apply_intensity_sum(data)
        data = self._apply_positive_constraints(data)

        return data

    def _apply_range_constraints(self, data: pd.DataFrame) -> pd.DataFrame:
        """Clip all variables to their valid ranges."""
        for var_name, var_config in self.variables.items():
            if var_name not in data.columns:
                continue

            var_range = var_config.get('range', [None, None])
            if var_range[0] is not None:
                data[var_name] = data[var_name].clip(lower=var_range[0])
            if var_range[1] is not None:
                data[var_name] = data[var_name].clip(upper=var_range[1])

        return data

    def _apply_bmi_constraints(self, data: pd.DataFrame) -> pd.DataFrame:
        """Ensure BMI is within reasonable range [16, 40]."""
        if 'height' not in data.columns or 'weight' not in data.columns:
            return data

        # Calculate BMI
        height_m = data['height'] / 100
        bmi = data['weight'] / (height_m ** 2)

        # Fix violations
        mask_low = bmi < 16
        mask_high = bmi > 40

        # Adjust weight to bring BMI into range
        if mask_low.any():
            data.loc[mask_low, 'weight'] = 16 * (data.loc[mask_low, 'height'] / 100) ** 2

        if mask_high.any():
            data.loc[mask_high, 'weight'] = 40 * (data.loc[mask_high, 'height'] / 100) ** 2

        return data

    def _apply_performance_ordering(self, data: pd.DataFrame) -> pd.DataFrame:
        """Ensure VAerT < VAnT < Vmax."""
        has_vars = all(v in data.columns for v in ['vaert', 'vant', 'vmax'])
        if not has_vars:
            return data

        # Fix ordering violations
        for idx in data.index:
            if pd.notna(data.loc[idx, 'vaert']) and pd.notna(data.loc[idx, 'vant']):
                if data.loc[idx, 'vaert'] >= data.loc[idx, 'vant']:
                    # Swap with small margin
                    data.loc[idx, 'vaert'] = data.loc[idx, 'vant'] - 0.2

            if pd.notna(data.loc[idx, 'vant']) and pd.notna(data.loc[idx, 'vmax']):
                if data.loc[idx, 'vant'] >= data.loc[idx, 'vmax']:
                    data.loc[idx, 'vant'] = data.loc[idx, 'vmax'] - 0.2

            # Ensure VAerT < Vmax as well
            if pd.notna(data.loc[idx, 'vaert']) and pd.notna(data.loc[idx, 'vmax']):
                if data.loc[idx, 'vaert'] >= data.loc[idx, 'vmax']:
                    data.loc[idx, 'vaert'] = data.loc[idx, 'vmax'] - 0.4

        return data

    def _apply_hrv_relationships(self, data: pd.DataFrame) -> pd.DataFrame:
        """Ensure RMSSD <= SDRR and other HRV relationships."""
        if 'rmssd' in data.columns and 'sdrr' in data.columns:
            # RMSSD should be <= SDRR
            mask = (pd.notna(data['rmssd']) & pd.notna(data['sdrr']) &
                   (data['rmssd'] > data['sdrr']))

            if mask.any():
                data.loc[mask, 'rmssd'] = data.loc[mask, 'sdrr'] * 0.9

        # Ensure VLF < LF (frequency ordering)
        if 'vlf' in data.columns and 'lf' in data.columns:
            mask = (pd.notna(data['vlf']) & pd.notna(data['lf']) &
                   (data['vlf'] >= data['lf']))

            if mask.any():
                data.loc[mask, 'vlf'] = data.loc[mask, 'lf'] - 0.5

        # Ensure night HR < HR max
        if 'night_hr' in data.columns and 'hr_max' in data.columns:
            mask = (pd.notna(data['night_hr']) & pd.notna(data['hr_max']) &
                   (data['night_hr'] >= data['hr_max']))

            if mask.any():
                data.loc[mask, 'night_hr'] = data.loc[mask, 'hr_max'] * 0.5

        return data

    def _apply_intensity_sum(self, data: pd.DataFrame) -> pd.DataFrame:
        """Ensure intensity percentages sum to 100."""
        intensity_vars = ['low_intensity_pct', 'moderate_intensity_pct', 'high_intensity_pct']

        if not all(v in data.columns for v in intensity_vars):
            return data

        # Normalize rows where all three are present
        mask = data[intensity_vars].notna().all(axis=1)

        if mask.any():
            intensity_sum = data.loc[mask, intensity_vars].sum(axis=1)

            # Avoid division by zero
            intensity_sum = intensity_sum.replace(0, 1)

            # Normalize to 100
            data.loc[mask, intensity_vars] = (
                data.loc[mask, intensity_vars].div(intensity_sum, axis=0) * 100
            )

            # Apply range constraints after normalization to preserve schema compliance
            for var_name in intensity_vars:
                var_range = self.variables[var_name].get('range', [None, None])
                if var_range[0] is not None:
                    data.loc[mask, var_name] = data.loc[mask, var_name].clip(lower=var_range[0])
                if var_range[1] is not None:
                    data.loc[mask, var_name] = data.loc[mask, var_name].clip(upper=var_range[1])

            # Re-normalize after clipping to maintain sum=100
            intensity_sum = data.loc[mask, intensity_vars].sum(axis=1)
            intensity_sum = intensity_sum.replace(0, 1)
            data.loc[mask, intensity_vars] = (
                data.loc[mask, intensity_vars].div(intensity_sum, axis=0) * 100
            )

        return data

    def _apply_positive_constraints(self, data: pd.DataFrame) -> pd.DataFrame:
        """Ensure variables that must be positive are > 0."""
        for var_name, var_config in self.variables.items():
            if var_name not in data.columns:
                continue

            constraints = var_config.get('constraints', [])

            if 'positive' in constraints:
                # Clip to small positive value
                data[var_name] = data[var_name].clip(lower=0.01)

            elif 'non_negative' in constraints:
                # Clip to zero
                data[var_name] = data[var_name].clip(lower=0)

        return data

    def validate_constraints(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate that all constraints are satisfied.

        Returns:
            Dictionary with validation results
        """
        results = {
            'valid': True,
            'violations': []
        }

        # Check BMI
        if 'height' in data.columns and 'weight' in data.columns:
            height_m = data['height'] / 100
            bmi = data['weight'] / (height_m ** 2)
            bmi_violations = ((bmi < 16) | (bmi > 40)).sum()

            if bmi_violations > 0:
                results['valid'] = False
                results['violations'].append(f"BMI violations: {bmi_violations} samples")

        # Check performance ordering
        if all(v in data.columns for v in ['vaert', 'vant', 'vmax']):
            order_violations = (
                (data['vaert'] >= data['vant']) |
                (data['vant'] >= data['vmax'])
            ).sum()

            if order_violations > 0:
                results['valid'] = False
                results['violations'].append(
                    f"Performance ordering violations: {order_violations} samples"
                )

        # Check intensity sum
        intensity_vars = ['low_intensity_pct', 'moderate_intensity_pct', 'high_intensity_pct']
        if all(v in data.columns for v in intensity_vars):
            mask = data[intensity_vars].notna().all(axis=1)
            intensity_sum = data.loc[mask, intensity_vars].sum(axis=1)
            sum_violations = (~np.isclose(intensity_sum, 100, atol=0.1)).sum()

            if sum_violations > 0:
                results['valid'] = False
                results['violations'].append(
                    f"Intensity sum violations: {sum_violations} samples"
                )

        # Check ranges
        for var_name, var_config in self.variables.items():
            if var_name not in data.columns:
                continue

            var_range = var_config.get('range', [None, None])
            if var_range[0] is not None:
                below = (data[var_name] < var_range[0]).sum()
                if below > 0:
                    results['valid'] = False
                    results['violations'].append(
                        f"{var_name} below minimum: {below} samples"
                    )

            if var_range[1] is not None:
                above = (data[var_name] > var_range[1]).sum()
                if above > 0:
                    results['valid'] = False
                    results['violations'].append(
                        f"{var_name} above maximum: {above} samples"
                    )

        return results
