"""Main synthetic data generator using Gaussian Copula."""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any, Optional, List
from scipy import stats
from sklearn.covariance import ledoit_wolf

from .encoders import create_encoder, CompositionalEncoder
from .constraints import ConstraintEnforcer
from .biological_realism import BiologicalRealism


class FitnessDataGenerator:
    """
    Synthetic fitness data generator using Gaussian Copula.

    This generator:
    1. Fits marginal distributions for each variable
    2. Estimates correlation structure using shrinkage
    3. Samples from Gaussian copula
    4. Applies biological constraints
    5. Injects MCAR missingness
    """

    def __init__(self, schema_path: str = 'schema.json'):
        """Initialize generator with schema."""
        with open(schema_path, 'r') as f:
            self.schema = json.load(f)

        self.variables = self.schema['variables']
        self.var_names = list(self.variables.keys())
        self.n_vars = len(self.var_names)

        self.encoders = {}
        self.correlation_matrix = None
        self.constraint_enforcer = ConstraintEnforcer(self.schema)
        self.biological_realism = BiologicalRealism()

        self.fitted = False

    def fit(self, data: Optional[pd.DataFrame] = None) -> 'FitnessDataGenerator':
        """
        Fit generator to data.

        If no data provided, uses statistics from schema to create synthetic distributions.

        Args:
            data: Optional real data to fit to. If None, uses schema statistics.
        """
        if data is None:
            # Use schema statistics to create mock data for fitting
            data = self._create_mock_data_from_schema()

        # Handle compositional variables separately
        intensity_vars = ['low_intensity_pct', 'moderate_intensity_pct', 'high_intensity_pct']
        compositional_mask = [var in intensity_vars for var in self.var_names]

        # Fit individual encoders
        self.encoders = {}

        for var_name in self.var_names:
            if var_name in intensity_vars:
                # Skip - will handle together
                continue

            if var_name in data.columns:
                encoder = create_encoder(var_name, self.variables[var_name])
                encoder.fit(data[var_name].values)
                self.encoders[var_name] = encoder

        # Fit compositional encoder for intensity variables
        if all(v in data.columns for v in intensity_vars):
            intensity_data = data[intensity_vars].values
            comp_encoder = CompositionalEncoder(
                intensity_vars,
                {v: self.variables[v] for v in intensity_vars}
            )
            comp_encoder.fit(intensity_data)
            self.encoders['intensity_compositional'] = comp_encoder

        # Transform data to standard normal space
        encoded_data = self._encode_data(data)

        # Estimate correlation matrix with shrinkage for small samples
        clean_encoded = encoded_data.dropna()

        if len(clean_encoded) > 0:
            # Use Ledoit-Wolf shrinkage for robust correlation estimation
            cov_shrunk, _ = ledoit_wolf(clean_encoded.values)

            # Convert covariance to correlation
            std_diag = np.sqrt(np.diag(cov_shrunk))
            self.correlation_matrix = cov_shrunk / np.outer(std_diag, std_diag)

            # Ensure positive definite
            eigvals, eigvecs = np.linalg.eigh(self.correlation_matrix)
            eigvals = np.maximum(eigvals, 1e-6)
            self.correlation_matrix = eigvecs @ np.diag(eigvals) @ eigvecs.T

            # Re-normalize to correlation matrix
            d = np.sqrt(np.diag(self.correlation_matrix))
            self.correlation_matrix = self.correlation_matrix / np.outer(d, d)
        else:
            # Fall back to identity if not enough data
            self.correlation_matrix = np.eye(encoded_data.shape[1])

        self.fitted = True
        return self

    def _create_mock_data_from_schema(self, seed: int = 12345) -> pd.DataFrame:
        """Create mock data from schema statistics for fitting.

        Args:
            seed: Random seed for deterministic mock data generation
        """
        # Set seed for reproducible mock data
        np.random.seed(seed)

        n_samples = 100

        data = {}

        for var_name, var_config in self.variables.items():
            stats_dict = var_config.get('stats', {})
            mean = stats_dict.get('mean', 0)
            std = stats_dict.get('std', 1)

            # Generate data based on distribution
            dist_type = var_config.get('distribution', 'norm')

            if dist_type == 'lognormal':
                # Generate lognormal data
                data[var_name] = np.random.lognormal(
                    mean=np.log(max(mean, 0.1)),
                    sigma=0.5,
                    size=n_samples
                )
            elif var_config['type'] == 'ordinal':
                # Generate ordinal data
                var_range = var_config['range']
                data[var_name] = np.random.choice(
                    np.arange(var_range[0], var_range[1] + 1),
                    size=n_samples
                )
            else:
                # Generate normal data
                data[var_name] = np.random.normal(mean, std, n_samples)

        return pd.DataFrame(data)

    def _encode_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Encode data to standard normal space."""
        encoded = pd.DataFrame(index=data.index)

        # Encode regular variables
        for var_name, encoder in self.encoders.items():
            if var_name == 'intensity_compositional':
                continue

            if var_name in data.columns:
                encoded[var_name] = encoder.transform(data[var_name].values)

        # Handle compositional variables
        intensity_vars = ['low_intensity_pct', 'moderate_intensity_pct', 'high_intensity_pct']
        if 'intensity_compositional' in self.encoders:
            comp_encoder = self.encoders['intensity_compositional']
            intensity_data = data[intensity_vars].values
            encoded_intensity = comp_encoder.transform(intensity_data)

            # Store first n-1 components
            for i in range(len(intensity_vars) - 1):
                encoded[f'intensity_comp_{i}'] = encoded_intensity[:, i]

        return encoded

    def _decode_data(self, encoded: pd.DataFrame) -> pd.DataFrame:
        """Decode data from standard normal space."""
        decoded = pd.DataFrame(index=encoded.index)

        # Decode regular variables
        for var_name, encoder in self.encoders.items():
            if var_name == 'intensity_compositional':
                continue

            if var_name in encoded.columns:
                decoded[var_name] = encoder.inverse_transform(encoded[var_name].values)

        # Handle compositional variables
        intensity_vars = ['low_intensity_pct', 'moderate_intensity_pct', 'high_intensity_pct']
        if 'intensity_compositional' in self.encoders:
            comp_encoder = self.encoders['intensity_compositional']

            # Extract compositional components
            comp_cols = [f'intensity_comp_{i}' for i in range(len(intensity_vars) - 1)]
            if all(col in encoded.columns for col in comp_cols):
                comp_data = encoded[comp_cols].values
                decoded_intensity = comp_encoder.inverse_transform(comp_data)

                for i, var_name in enumerate(intensity_vars):
                    decoded[var_name] = decoded_intensity[:, i]

        return decoded

    def generate(self, n: int = 50, seed: Optional[int] = 42, apply_realism: bool = True) -> pd.DataFrame:
        """
        Generate synthetic data.

        Args:
            n: Number of samples to generate
            seed: Random seed for reproducibility
            apply_realism: Whether to apply biological realism adjustments (default: True)

        Returns:
            DataFrame with synthetic data
        """
        if not self.fitted:
            raise ValueError("Generator not fitted. Call fit() first.")

        np.random.seed(seed)

        # Set seed for biological realism if enabled
        if apply_realism:
            self.biological_realism = BiologicalRealism(seed=seed)

        # Determine number of encoded dimensions
        n_encoded = len(self.encoders) - (1 if 'intensity_compositional' in self.encoders else 0)

        # Add compositional dimensions
        intensity_vars = ['low_intensity_pct', 'moderate_intensity_pct', 'high_intensity_pct']
        if 'intensity_compositional' in self.encoders:
            n_encoded += len(intensity_vars) - 1  # n-1 compositional components

        # Sample from multivariate normal
        if self.correlation_matrix.shape[0] == n_encoded:
            gaussian_samples = np.random.multivariate_normal(
                mean=np.zeros(n_encoded),
                cov=self.correlation_matrix,
                size=n
            )
        else:
            # Fallback to independent sampling
            gaussian_samples = np.random.normal(0, 1, size=(n, n_encoded))

        # Create encoded DataFrame
        col_names = [var for var in self.var_names
                    if var not in intensity_vars or var == intensity_vars[0]]

        # Add compositional column names
        if 'intensity_compositional' in self.encoders:
            # Remove last intensity var, add compositional components
            col_names = [c for c in col_names if c not in intensity_vars]
            col_names.extend([f'intensity_comp_{i}' for i in range(len(intensity_vars) - 1)])

        encoded_df = pd.DataFrame(gaussian_samples, columns=col_names[:n_encoded])

        # Decode to original space
        decoded = self._decode_data(encoded_df)

        # Apply biological realism adjustments (if enabled)
        if apply_realism:
            decoded = self.biological_realism.apply(decoded)

        # Apply constraints (re-enforce after biological adjustments)
        constrained = self.constraint_enforcer.apply_constraints(decoded)

        # Inject MCAR missingness
        final_data = self._inject_missingness(constrained)

        # Reorder columns to match schema, but preserve generated columns (like 'gender')
        schema_cols = [c for c in self.var_names if c in final_data.columns]
        generated_cols = [c for c in final_data.columns if c not in self.var_names]
        final_data = final_data[generated_cols + schema_cols]

        return final_data

    def _inject_missingness(self, data: pd.DataFrame) -> pd.DataFrame:
        """Inject MCAR missingness at specified rates."""
        data_missing = data.copy()

        missingness_config = self.schema.get('missingness', {})
        target_range = missingness_config.get('target_overall_rate', [0.05, 0.10])

        for var_name in data.columns:
            if var_name not in self.variables:
                continue

            # Get target missingness rate (5-10%)
            target_rate = np.random.uniform(target_range[0], target_range[1])

            # Create random mask
            n_samples = len(data)
            n_missing = int(n_samples * target_rate)

            if n_missing > 0:
                missing_indices = np.random.choice(
                    n_samples,
                    size=n_missing,
                    replace=False
                )
                data_missing.loc[data_missing.index[missing_indices], var_name] = np.nan

        return data_missing

    def save(self, filepath: str):
        """Save fitted generator (encoders and correlation matrix)."""
        if not self.fitted:
            raise ValueError("Cannot save unfitted generator")

        save_data = {
            'correlation_matrix': self.correlation_matrix.tolist(),
            'var_names': self.var_names
        }

        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(save_data, f, indent=2)

    def load(self, filepath: str):
        """Load fitted generator."""
        with open(filepath, 'r') as f:
            save_data = json.load(f)

        self.correlation_matrix = np.array(save_data['correlation_matrix'])
        self.fitted = True
