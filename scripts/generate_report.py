#!/usr/bin/env python3
"""Generate validation report for synthetic data."""

import sys
from pathlib import Path

# Add project root to Python path (enables src imports)
PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
from src.validation import generate_validation_report


def main():
    """Generate validation report from synthetic data."""
    # Resolve paths relative to project root
    data_path = PROJECT_ROOT / 'data' / 'synthetic_wellbeing_50.csv'
    schema_path = PROJECT_ROOT / 'schema.json'
    output_path = PROJECT_ROOT / 'results' / 'validation_report.md'

    # Verify input files exist
    if not data_path.exists():
        print(f"❌ Error: Data file not found: {data_path}")
        print("   Please run generation.py first to generate synthetic data.")
        sys.exit(1)

    if not schema_path.exists():
        print(f"❌ Error: Schema file not found: {schema_path}")
        sys.exit(1)

    # Load synthetic data
    print(f"📂 Loading data from: {data_path}")
    synthetic_data = pd.read_csv(data_path)

    # Generate validation report
    print(f"🔍 Generating validation report...")
    generate_validation_report(
        synthetic_data=synthetic_data,
        schema_path=str(schema_path),
        output_path=str(output_path)
    )

    print(f"✅ Validation report generated successfully!")
    print(f"📄 Report saved to: {output_path}")


if __name__ == '__main__':
    main()
