#!/usr/bin/env python3
"""Generate validation report for synthetic data."""

import pandas as pd
from src.validation import generate_validation_report

# Load synthetic data
synthetic_data = pd.DataFrame(pd.read_csv('data/synthetic_wellbeing_50.csv'))

# Generate validation report
generate_validation_report(
    synthetic_data=synthetic_data,
    schema_path='schema.json',
    output_path='results/validation_report.md'
)

print("✅ Validation report generated successfully!")
