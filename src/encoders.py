"""Variable encoders for different data types."""

import numpy as np
from scipy import stats
from typing import Dict, Any, Tuple


class VariableEncoder:
    """Base class for variable encoding/decoding."""

    def __init__(self, var_name: str, config: Dict[str, Any]):
        self.var_name = var_name
        self.config = config
        self.fitted = False

    def fit(self, data: np.ndarray) -> 'VariableEncoder':
        """Fit encoder to data."""
        raise NotImplementedError

    def transform(self, data: np.ndarray) -> np.ndarray:
        """Transform data to standard normal space."""
        raise NotImplementedError

    def inverse_transform(self, data: np.ndarray) -> np.ndarray:
        """Transform from standard normal space to original."""
        raise NotImplementedError


class ContinuousEncoder(VariableEncoder):
    """Encoder for continuous variables."""

    def fit(self, data: np.ndarray) -> 'ContinuousEncoder':
        """Fit continuous distribution."""
        # Remove missing values
        clean_data = data[~np.isnan(data)]

        if len(clean_data) == 0:
            raise ValueError(f"No valid data for {self.var_name}")

        # Check if positive-only (log-normal candidate)
        is_positive = np.all(clean_data > 0)

        # Robust outlier detection
        q1, q3 = np.percentile(clean_data, [25, 75])
        iqr = q3 - q1
        mask = (clean_data >= q1 - 3*iqr) & (clean_data <= q3 + 3*iqr)
        clean_data = clean_data[mask]

        # Store range for clipping
        self.data_min = float(self.config.get('range', [None, None])[0] or clean_data.min())
        self.data_max = float(self.config.get('range', [None, None])[1] or clean_data.max())

        # Fit distribution
        if is_positive and 'distribution' in self.config and self.config['distribution'] == 'lognormal':
            # Log-normal distribution for hormones, etc.
            shape, loc, scale = stats.lognorm.fit(clean_data, floc=0)
            self.dist_type = 'lognorm'
            self.dist_params = (shape, loc, scale)
        else:
            # Gaussian distribution
            mean, std = clean_data.mean(), clean_data.std()
            self.dist_type = 'norm'
            self.dist_params = (mean, std)

        self.fitted = True
        return self

    def transform(self, data: np.ndarray) -> np.ndarray:
        """Transform to standard normal space."""
        if not self.fitted:
            raise ValueError(f"Encoder for {self.var_name} not fitted")

        # Handle missing values
        mask = ~np.isnan(data)
        result = np.full_like(data, np.nan, dtype=float)

        if mask.sum() == 0:
            return result

        # Transform through CDF
        if self.dist_type == 'lognorm':
            cdf_vals = stats.lognorm.cdf(data[mask], *self.dist_params)
        else:
            cdf_vals = stats.norm.cdf(data[mask], *self.dist_params)

        # Clip to avoid infinities
        cdf_vals = np.clip(cdf_vals, 1e-6, 1 - 1e-6)

        # Transform to standard normal
        result[mask] = stats.norm.ppf(cdf_vals)

        return result

    def inverse_transform(self, data: np.ndarray) -> np.ndarray:
        """Transform from standard normal space."""
        if not self.fitted:
            raise ValueError(f"Encoder for {self.var_name} not fitted")

        # Handle missing values
        mask = ~np.isnan(data)
        result = np.full_like(data, np.nan, dtype=float)

        if mask.sum() == 0:
            return result

        # Transform through inverse CDF
        uniform_vals = stats.norm.cdf(data[mask])

        if self.dist_type == 'lognorm':
            result[mask] = stats.lognorm.ppf(uniform_vals, *self.dist_params)
        else:
            result[mask] = stats.norm.ppf(uniform_vals, *self.dist_params)

        # Clip to valid range
        result[mask] = np.clip(result[mask], self.data_min, self.data_max)

        # Apply integer constraint if needed
        if 'integer_values' in self.config.get('constraints', []):
            result[mask] = np.round(result[mask])

        return result


class OrdinalEncoder(VariableEncoder):
    """Encoder for ordinal categorical variables."""

    def fit(self, data: np.ndarray) -> 'OrdinalEncoder':
        """Fit ordinal encoder."""
        clean_data = data[~np.isnan(data)]

        if len(clean_data) == 0:
            raise ValueError(f"No valid data for {self.var_name}")

        self.categories = np.sort(np.unique(clean_data))
        self.n_categories = len(self.categories)

        # Store empirical probabilities
        counts = np.array([np.sum(clean_data == cat) for cat in self.categories])
        self.probs = counts / counts.sum()

        # Apply Laplace smoothing
        alpha = 0.5
        self.probs_smoothed = (counts + alpha) / (counts.sum() + alpha * self.n_categories)

        # Compute cumulative distribution
        self.cdf = np.cumsum(self.probs_smoothed)

        # Store range
        self.data_min = float(self.categories.min())
        self.data_max = float(self.categories.max())

        self.fitted = True
        return self

    def transform(self, data: np.ndarray) -> np.ndarray:
        """Transform ordinal to standard normal."""
        if not self.fitted:
            raise ValueError(f"Encoder for {self.var_name} not fitted")

        mask = ~np.isnan(data)
        result = np.full_like(data, np.nan, dtype=float)

        if mask.sum() == 0:
            return result

        # Map categories to CDF values
        cdf_vals = np.zeros(mask.sum())
        for i, val in enumerate(data[mask]):
            idx = np.where(self.categories == val)[0]
            if len(idx) > 0:
                cdf_vals[i] = self.cdf[idx[0]]
            else:
                # Handle unseen category
                cdf_vals[i] = 0.5

        # Clip and transform to standard normal
        cdf_vals = np.clip(cdf_vals, 1e-6, 1 - 1e-6)
        result[mask] = stats.norm.ppf(cdf_vals)

        return result

    def inverse_transform(self, data: np.ndarray) -> np.ndarray:
        """Transform from standard normal to ordinal."""
        if not self.fitted:
            raise ValueError(f"Encoder for {self.var_name} not fitted")

        mask = ~np.isnan(data)
        result = np.full_like(data, np.nan, dtype=float)

        if mask.sum() == 0:
            return result

        # Transform to uniform
        uniform_vals = stats.norm.cdf(data[mask])

        # Map to categories using quantiles
        result_vals = np.zeros(mask.sum())
        for i, u in enumerate(uniform_vals):
            idx = np.searchsorted(self.cdf, u)
            idx = min(idx, self.n_categories - 1)
            result_vals[i] = self.categories[idx]

        result[mask] = result_vals

        return result


class CompositionalEncoder(VariableEncoder):
    """Encoder for compositional data (percentages that sum to 100)."""

    def __init__(self, var_names: list, configs: Dict[str, Dict[str, Any]]):
        """Initialize compositional encoder for multiple variables."""
        self.var_names = var_names
        self.configs = configs
        self.fitted = False
        self.n_components = len(var_names)

    def fit(self, data: np.ndarray) -> 'CompositionalEncoder':
        """
        Fit compositional encoder.

        Args:
            data: Array of shape (n_samples, n_components)
        """
        if data.shape[1] != self.n_components:
            raise ValueError(f"Expected {self.n_components} components, got {data.shape[1]}")

        # Store means for reference
        self.means = np.nanmean(data, axis=0)

        self.fitted = True
        return self

    def transform(self, data: np.ndarray) -> np.ndarray:
        """
        Transform compositional data to R^(k-1) using isometric log-ratio.

        Args:
            data: Array of shape (n_samples, n_components)

        Returns:
            Array of shape (n_samples, n_components-1)
        """
        if not self.fitted:
            raise ValueError("Compositional encoder not fitted")

        # Handle missing values
        mask = ~np.any(np.isnan(data), axis=1)
        result = np.full((len(data), self.n_components - 1), np.nan)

        if mask.sum() == 0:
            return result

        # Add small constant to avoid log(0)
        data_safe = data[mask] + 1e-6

        # Normalize to sum to 1
        data_normalized = data_safe / data_safe.sum(axis=1, keepdims=True)

        # Compute geometric mean (suppress scipy warnings for zero/negative values)
        import warnings
        from scipy.stats import gmean

        with warnings.catch_warnings():
            warnings.filterwarnings('ignore', category=RuntimeWarning)
            geom_mean = gmean(data_normalized, axis=1, keepdims=True)

        # Isometric log-ratio transform
        log_ratios = np.log(data_normalized[:, :-1] / geom_mean)

        result[mask] = log_ratios

        return result

    def inverse_transform(self, data: np.ndarray) -> np.ndarray:
        """
        Transform from R^(k-1) back to compositional space.

        Args:
            data: Array of shape (n_samples, n_components-1)

        Returns:
            Array of shape (n_samples, n_components) summing to 100
        """
        if not self.fitted:
            raise ValueError("Compositional encoder not fitted")

        # Handle missing values
        mask = ~np.any(np.isnan(data), axis=1)
        result = np.full((len(data), self.n_components), np.nan)

        if mask.sum() == 0:
            return result

        # Inverse ILR transform
        # Append zeros for last component
        log_ratios = np.column_stack([data[mask], np.zeros(mask.sum())])

        # Exponentiate
        Y = np.exp(log_ratios)

        # Normalize to sum to 100
        Y_normalized = Y / Y.sum(axis=1, keepdims=True) * 100

        # Apply range constraints to ensure schema compliance
        # Strategy: iteratively clip and renormalize until convergence
        for _ in range(5):  # Max 5 iterations
            for i, var_name in enumerate(self.var_names):
                var_config = self.configs[var_name]
                var_range = var_config.get('range', [None, None])

                if var_range[0] is not None or var_range[1] is not None:
                    min_val = var_range[0] if var_range[0] is not None else 0
                    max_val = var_range[1] if var_range[1] is not None else 100

                    Y_normalized[:, i] = np.clip(Y_normalized[:, i], min_val, max_val)

            # Re-normalize to ensure sum = 100
            Y_normalized = Y_normalized / Y_normalized.sum(axis=1, keepdims=True) * 100

        result[mask] = Y_normalized

        return result


def create_encoder(var_name: str, config: Dict[str, Any]) -> VariableEncoder:
    """Factory function to create appropriate encoder."""
    var_type = config.get('type', 'continuous')

    if var_type == 'ordinal':
        return OrdinalEncoder(var_name, config)
    elif var_type == 'continuous':
        return ContinuousEncoder(var_name, config)
    else:
        return ContinuousEncoder(var_name, config)
