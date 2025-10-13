#!/usr/bin/env python3
"""
CLI for synthetic fitness data generation.

Usage:
    python generation.py --n 50 --seed 42 --out synthetic_wellbeing_50.csv --schema schema.json
"""

import click
import pandas as pd
from pathlib import Path

from src.generator import FitnessDataGenerator


@click.command()
@click.option('--n', default=50, type=int, help='Number of samples to generate')
@click.option('--seed', default=42, type=int, help='Random seed for reproducibility')
@click.option('--out', default='data/synthetic_wellbeing_50.csv', type=str,
              help='Output CSV file path')
@click.option('--schema', default='schema.json', type=str,
              help='Path to schema.json')
@click.option('--validate', is_flag=True, help='Run validation after generation')
def generate(n: int, seed: int, out: str, schema: str, validate: bool):
    """Generate synthetic fitness data using Gaussian Copula."""
    click.echo(f"🏃 Generating {n} synthetic fitness athlete profiles...")
    click.echo(f"📊 Using schema: {schema}")
    click.echo(f"🎲 Random seed: {seed}")

    # Initialize generator
    generator = FitnessDataGenerator(schema_path=schema)

    # Fit generator (uses schema statistics)
    click.echo("🔧 Fitting generator to schema statistics...")
    generator.fit()

    # Generate synthetic data
    click.echo(f"✨ Generating {n} samples...")
    synthetic_data = generator.generate(n=n, seed=seed)

    # Save to CSV
    output_path = Path(out)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    synthetic_data.to_csv(output_path, index=False)
    click.echo(f"✅ Saved synthetic data to: {output_path}")

    # Display summary
    click.echo("\n📈 Summary Statistics:")
    click.echo(f"   - Variables: {len(synthetic_data.columns)}")
    click.echo(f"   - Samples: {len(synthetic_data)}")
    click.echo(f"   - Overall missingness: {synthetic_data.isna().sum().sum() / synthetic_data.size * 100:.1f}%")

    # Validate if requested
    if validate:
        click.echo("\n🔍 Running validation...")

        from src.constraints import ConstraintEnforcer
        import json

        with open(schema, 'r') as f:
            schema_data = json.load(f)

        enforcer = ConstraintEnforcer(schema_data)
        validation_results = enforcer.validate_constraints(synthetic_data)

        if validation_results['valid']:
            click.echo("✅ All constraints satisfied!")
        else:
            click.echo("⚠️  Constraint violations detected:")
            for violation in validation_results['violations']:
                click.echo(f"   - {violation}")

    click.echo("\n✨ Generation complete!")


if __name__ == '__main__':
    generate()
