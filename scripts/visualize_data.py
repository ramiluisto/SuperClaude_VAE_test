#!/usr/bin/env python3
"""
Comprehensive visualization suite for synthetic fitness data.

Creates multiple plots for data exploration and validation.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import json

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10


def infer_gender_from_testosterone(data: pd.DataFrame) -> pd.Series:
    """
    Infer gender from testosterone levels.

    Based on schema:
    - Male: 8-30 nmol/l
    - Female: 0.5-3 nmol/l
    """
    # Use threshold at midpoint: (3 + 8) / 2 = 5.5
    threshold = 5.5
    gender = data['testosterone'].apply(
        lambda x: 'Male' if pd.notna(x) and x > threshold else 'Female' if pd.notna(x) else 'Unknown'
    )
    return gender


def plot_height_vs_testosterone(data: pd.DataFrame, output_dir: Path):
    """Height vs Testosterone scatter plot with gender coloring."""
    print("📊 Creating height vs testosterone plot...")

    # Infer gender from testosterone levels
    data_plot = data[['height', 'testosterone']].dropna()
    gender = infer_gender_from_testosterone(data)
    data_plot['gender'] = gender[data_plot.index]

    fig, ax = plt.subplots(figsize=(10, 8))

    # Plot males (blue) and females (red)
    males = data_plot[data_plot['gender'] == 'Male']
    females = data_plot[data_plot['gender'] == 'Female']

    ax.scatter(males['height'], males['testosterone'],
              c='blue', s=100, alpha=0.6, label='Male', edgecolors='black', linewidth=0.5)
    ax.scatter(females['height'], females['testosterone'],
              c='red', s=100, alpha=0.6, label='Female', edgecolors='black', linewidth=0.5)

    ax.set_xlabel('Height (cm)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Testosterone (nmol/l)', fontsize=12, fontweight='bold')
    ax.set_title('Height vs Testosterone by Inferred Gender', fontsize=14, fontweight='bold', pad=20)
    ax.legend(fontsize=11, frameon=True, shadow=True)
    ax.grid(True, alpha=0.3)

    # Add reference lines for gender thresholds
    ax.axhline(y=3, color='red', linestyle='--', alpha=0.3, label='Female range upper')
    ax.axhline(y=8, color='blue', linestyle='--', alpha=0.3, label='Male range lower')

    plt.tight_layout()
    plt.savefig(output_dir / 'height_vs_testosterone.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Saved: height_vs_testosterone.png")


def plot_distributions(data: pd.DataFrame, output_dir: Path):
    """Distribution plots for key continuous variables."""
    print("📊 Creating distribution plots...")

    # Select key variables
    variables = [
        ('age', 'Age (years)'),
        ('vo2max', 'VO2max (l/min)'),
        ('weight', 'Weight (kg)'),
        ('height', 'Height (cm)'),
        ('cortisol', 'Cortisol (nmol/l)'),
        ('testosterone', 'Testosterone (nmol/l)'),
        ('hr_max', 'HR Max (bpm)'),
        ('training_years', 'Training Years')
    ]

    fig, axes = plt.subplots(3, 3, figsize=(15, 12))
    axes = axes.flatten()

    for idx, (var, label) in enumerate(variables):
        if var in data.columns:
            var_data = data[var].dropna()

            axes[idx].hist(var_data, bins=20, color='steelblue',
                          edgecolor='black', alpha=0.7)
            axes[idx].set_xlabel(label, fontweight='bold')
            axes[idx].set_ylabel('Frequency', fontweight='bold')
            axes[idx].set_title(f'Distribution: {label}', fontweight='bold')
            axes[idx].grid(True, alpha=0.3)

            # Add mean line
            mean_val = var_data.mean()
            axes[idx].axvline(mean_val, color='red', linestyle='--',
                             linewidth=2, label=f'Mean: {mean_val:.2f}')
            axes[idx].legend(fontsize=9)

    # Remove empty subplot
    fig.delaxes(axes[-1])

    plt.tight_layout()
    plt.savefig(output_dir / 'distributions.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Saved: distributions.png")


def plot_correlation_matrix(data: pd.DataFrame, output_dir: Path):
    """Correlation heatmap for numeric variables."""
    print("📊 Creating correlation matrix...")

    # Select numeric columns
    numeric_cols = data.select_dtypes(include=[np.number]).columns

    # Compute correlation
    corr = data[numeric_cols].corr()

    # Create mask for upper triangle
    mask = np.triu(np.ones_like(corr, dtype=bool))

    fig, ax = plt.subplots(figsize=(20, 16))

    sns.heatmap(corr, mask=mask, annot=False, cmap='coolwarm',
                center=0, square=True, linewidths=0.5,
                cbar_kws={"shrink": 0.8}, ax=ax,
                vmin=-1, vmax=1)

    ax.set_title('Correlation Matrix of Synthetic Data',
                fontsize=16, fontweight='bold', pad=20)

    plt.tight_layout()
    plt.savefig(output_dir / 'correlation_matrix.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Saved: correlation_matrix.png")


def plot_performance_relationships(data: pd.DataFrame, output_dir: Path):
    """Performance variable relationships."""
    print("📊 Creating performance relationship plots...")

    fig, axes = plt.subplots(2, 2, figsize=(14, 12))

    # VO2max vs Vmax
    ax = axes[0, 0]
    ax.scatter(data['vo2max'], data['vmax'], c='green', s=80, alpha=0.6, edgecolors='black')
    ax.set_xlabel('VO2max (l/min)', fontweight='bold')
    ax.set_ylabel('Vmax (km/h)', fontweight='bold')
    ax.set_title('VO2max vs Vmax', fontweight='bold')
    ax.grid(True, alpha=0.3)

    # Weight vs 1RM
    ax = axes[0, 1]
    ax.scatter(data['weight'], data['one_rm'], c='orange', s=80, alpha=0.6, edgecolors='black')
    ax.set_xlabel('Weight (kg)', fontweight='bold')
    ax.set_ylabel('1RM (kg)', fontweight='bold')
    ax.set_title('Weight vs 1-Rep Max', fontweight='bold')
    ax.grid(True, alpha=0.3)

    # Height vs Weight (BMI relationship)
    ax = axes[1, 0]
    height_m = data['height'] / 100
    bmi = data['weight'] / (height_m ** 2)
    scatter = ax.scatter(data['height'], data['weight'], c=bmi, s=80,
                        cmap='RdYlGn_r', alpha=0.6, edgecolors='black',
                        vmin=16, vmax=40)
    ax.set_xlabel('Height (cm)', fontweight='bold')
    ax.set_ylabel('Weight (kg)', fontweight='bold')
    ax.set_title('Height vs Weight (colored by BMI)', fontweight='bold')
    ax.grid(True, alpha=0.3)
    plt.colorbar(scatter, ax=ax, label='BMI')

    # Performance ordering: VAerT < VAnT < Vmax
    ax = axes[1, 1]
    performance_data = data[['vaert', 'vant', 'vmax']].dropna()

    for idx, row in performance_data.iterrows():
        ax.plot([1, 2, 3], [row['vaert'], row['vant'], row['vmax']],
               'o-', alpha=0.3, color='steelblue')

    # Add means
    means = [performance_data['vaert'].mean(),
             performance_data['vant'].mean(),
             performance_data['vmax'].mean()]
    ax.plot([1, 2, 3], means, 'ro-', linewidth=3, markersize=10, label='Mean')

    ax.set_xticks([1, 2, 3])
    ax.set_xticklabels(['VAerT', 'VAnT', 'Vmax'], fontweight='bold')
    ax.set_ylabel('Velocity (km/h)', fontweight='bold')
    ax.set_title('Performance Velocity Ordering', fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_dir / 'performance_relationships.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Saved: performance_relationships.png")


def plot_training_intensity_distribution(data: pd.DataFrame, output_dir: Path):
    """Training intensity distribution visualization."""
    print("📊 Creating training intensity plots...")

    intensity_vars = ['low_intensity_pct', 'moderate_intensity_pct', 'high_intensity_pct']
    intensity_data = data[intensity_vars].dropna()

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # Stacked bar chart
    ax = axes[0]
    intensity_data_subset = intensity_data.head(30)  # Show first 30 for clarity

    x = np.arange(len(intensity_data_subset))
    width = 0.8

    p1 = ax.bar(x, intensity_data_subset['low_intensity_pct'], width,
               label='Low', color='lightgreen', edgecolor='black')
    p2 = ax.bar(x, intensity_data_subset['moderate_intensity_pct'], width,
               bottom=intensity_data_subset['low_intensity_pct'],
               label='Moderate', color='yellow', edgecolor='black')
    p3 = ax.bar(x, intensity_data_subset['high_intensity_pct'], width,
               bottom=intensity_data_subset['low_intensity_pct'] +
                      intensity_data_subset['moderate_intensity_pct'],
               label='High', color='red', edgecolor='black')

    ax.set_ylabel('Percentage (%)', fontweight='bold')
    ax.set_xlabel('Sample Index', fontweight='bold')
    ax.set_title('Training Intensity Distribution (First 30 Samples)', fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')

    # Box plots
    ax = axes[1]
    intensity_data_plot = pd.DataFrame({
        'Low': intensity_data['low_intensity_pct'],
        'Moderate': intensity_data['moderate_intensity_pct'],
        'High': intensity_data['high_intensity_pct']
    })

    bp = ax.boxplot([intensity_data_plot['Low'],
                     intensity_data_plot['Moderate'],
                     intensity_data_plot['High']],
                    labels=['Low', 'Moderate', 'High'],
                    patch_artist=True)

    # Color boxes
    colors = ['lightgreen', 'yellow', 'red']
    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_edgecolor('black')
        patch.set_linewidth(1.5)

    ax.set_ylabel('Percentage (%)', fontweight='bold')
    ax.set_xlabel('Intensity Level', fontweight='bold')
    ax.set_title('Training Intensity Distribution (All Samples)', fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')

    plt.tight_layout()
    plt.savefig(output_dir / 'training_intensity.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Saved: training_intensity.png")


def plot_hrv_analysis(data: pd.DataFrame, output_dir: Path):
    """HRV (Heart Rate Variability) analysis plots."""
    print("📊 Creating HRV analysis plots...")

    fig, axes = plt.subplots(2, 2, figsize=(14, 12))

    # RMSSD vs SDRR
    ax = axes[0, 0]
    hrv_data = data[['rmssd', 'sdrr']].dropna()
    ax.scatter(hrv_data['sdrr'], hrv_data['rmssd'], c='purple', s=80, alpha=0.6, edgecolors='black')

    # Add diagonal line (RMSSD = SDRR)
    max_val = max(hrv_data['sdrr'].max(), hrv_data['rmssd'].max())
    ax.plot([0, max_val], [0, max_val], 'r--', linewidth=2, label='RMSSD = SDRR')

    ax.set_xlabel('SDRR (ms)', fontweight='bold')
    ax.set_ylabel('RMSSD (ms)', fontweight='bold')
    ax.set_title('RMSSD vs SDRR (should be RMSSD ≤ SDRR)', fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)

    # Frequency domain: LF vs HF
    ax = axes[0, 1]
    freq_data = data[['lf', 'hf']].dropna()
    ax.scatter(freq_data['lf'], freq_data['hf'], c='teal', s=80, alpha=0.6, edgecolors='black')
    ax.set_xlabel('LF (ln(ms²))', fontweight='bold')
    ax.set_ylabel('HF (ln(ms²))', fontweight='bold')
    ax.set_title('Low Frequency vs High Frequency Power', fontweight='bold')
    ax.grid(True, alpha=0.3)

    # Night HR distribution
    ax = axes[1, 0]
    night_hr_data = data['night_hr'].dropna()
    ax.hist(night_hr_data, bins=20, color='navy', edgecolor='black', alpha=0.7)
    ax.axvline(night_hr_data.mean(), color='red', linestyle='--',
              linewidth=2, label=f'Mean: {night_hr_data.mean():.1f}')
    ax.set_xlabel('Night HR (bpm)', fontweight='bold')
    ax.set_ylabel('Frequency', fontweight='bold')
    ax.set_title('Nocturnal Heart Rate Distribution', fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)

    # Night HR vs RMSSD
    ax = axes[1, 1]
    hrv_night = data[['night_hr', 'rmssd']].dropna()
    ax.scatter(hrv_night['night_hr'], hrv_night['rmssd'], c='darkgreen', s=80, alpha=0.6, edgecolors='black')
    ax.set_xlabel('Night HR (bpm)', fontweight='bold')
    ax.set_ylabel('RMSSD (ms)', fontweight='bold')
    ax.set_title('Night HR vs RMSSD (inverse relationship expected)', fontweight='bold')
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_dir / 'hrv_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Saved: hrv_analysis.png")


def plot_missingness_patterns(data: pd.DataFrame, output_dir: Path):
    """Visualize missingness patterns."""
    print("📊 Creating missingness pattern plots...")

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    # Missingness heatmap
    ax = axes[0]
    missing = data.isnull().astype(int)

    # Show subset of variables for clarity
    vars_to_show = list(data.columns[:20])
    missing_subset = missing[vars_to_show]

    im = ax.imshow(missing_subset.T, cmap='RdYlGn_r', aspect='auto', interpolation='nearest')
    ax.set_yticks(range(len(vars_to_show)))
    ax.set_yticklabels(vars_to_show, fontsize=8)
    ax.set_xlabel('Sample Index', fontweight='bold')
    ax.set_title('Missingness Pattern (First 20 Variables)', fontweight='bold')
    plt.colorbar(im, ax=ax, label='Missing (1) / Present (0)')

    # Missingness percentage by variable
    ax = axes[1]
    missing_pct = (data.isnull().sum() / len(data) * 100).sort_values(ascending=False)

    colors = ['red' if x > 10 else 'orange' if x > 5 else 'green' for x in missing_pct.values]

    ax.barh(range(len(missing_pct)), missing_pct.values, color=colors, edgecolor='black')
    ax.set_yticks(range(len(missing_pct)))
    ax.set_yticklabels(missing_pct.index, fontsize=7)
    ax.set_xlabel('Missing Percentage (%)', fontweight='bold')
    ax.set_title('Missingness by Variable', fontweight='bold')
    ax.axvline(x=5, color='orange', linestyle='--', linewidth=1.5, label='5% threshold')
    ax.axvline(x=10, color='red', linestyle='--', linewidth=1.5, label='10% threshold')
    ax.legend()
    ax.grid(True, alpha=0.3, axis='x')

    plt.tight_layout()
    plt.savefig(output_dir / 'missingness_patterns.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Saved: missingness_patterns.png")


def plot_bmi_analysis(data: pd.DataFrame, output_dir: Path):
    """BMI distribution and analysis."""
    print("📊 Creating BMI analysis plots...")

    # Calculate BMI
    height_m = data['height'] / 100
    bmi = data['weight'] / (height_m ** 2)

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # BMI distribution
    ax = axes[0]
    bmi_clean = bmi.dropna()

    ax.hist(bmi_clean, bins=25, color='skyblue', edgecolor='black', alpha=0.7)
    ax.axvline(bmi_clean.mean(), color='red', linestyle='--',
              linewidth=2, label=f'Mean: {bmi_clean.mean():.1f}')
    ax.axvspan(16, 18.5, alpha=0.2, color='yellow', label='Underweight')
    ax.axvspan(18.5, 25, alpha=0.2, color='green', label='Normal')
    ax.axvspan(25, 30, alpha=0.2, color='orange', label='Overweight')
    ax.axvspan(30, 40, alpha=0.2, color='red', label='Obese')

    ax.set_xlabel('BMI', fontweight='bold')
    ax.set_ylabel('Frequency', fontweight='bold')
    ax.set_title('BMI Distribution with WHO Categories', fontweight='bold')
    ax.legend(loc='upper right', fontsize=9)
    ax.grid(True, alpha=0.3)

    # BMI categories pie chart
    ax = axes[1]

    categories = []
    for b in bmi_clean:
        if b < 18.5:
            categories.append('Underweight')
        elif b < 25:
            categories.append('Normal')
        elif b < 30:
            categories.append('Overweight')
        else:
            categories.append('Obese')

    category_counts = pd.Series(categories).value_counts()
    colors_pie = {'Underweight': 'yellow', 'Normal': 'green',
                  'Overweight': 'orange', 'Obese': 'red'}
    colors = [colors_pie.get(cat, 'gray') for cat in category_counts.index]

    wedges, texts, autotexts = ax.pie(category_counts.values, labels=category_counts.index,
                                       autopct='%1.1f%%', colors=colors, startangle=90,
                                       textprops={'fontweight': 'bold'})

    ax.set_title('BMI Category Distribution', fontweight='bold')

    plt.tight_layout()
    plt.savefig(output_dir / 'bmi_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Saved: bmi_analysis.png")


def plot_training_analysis(data: pd.DataFrame, output_dir: Path):
    """Training volume and characteristics analysis."""
    print("📊 Creating training analysis plots...")

    fig, axes = plt.subplots(2, 2, figsize=(14, 12))

    # Training years distribution
    ax = axes[0, 0]
    training_years = data['training_years'].dropna()
    ax.hist(training_years, bins=20, color='brown', edgecolor='black', alpha=0.7)
    ax.axvline(training_years.mean(), color='red', linestyle='--',
              linewidth=2, label=f'Mean: {training_years.mean():.1f}')
    ax.set_xlabel('Training Years', fontweight='bold')
    ax.set_ylabel('Frequency', fontweight='bold')
    ax.set_title('Training Experience Distribution', fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)

    # Running volume
    ax = axes[0, 1]
    running_km = data['running_km_per_wk'].dropna()
    ax.hist(running_km, bins=20, color='darkgreen', edgecolor='black', alpha=0.7)
    ax.axvline(running_km.mean(), color='red', linestyle='--',
              linewidth=2, label=f'Mean: {running_km.mean():.1f}')
    ax.set_xlabel('Running Volume (km/week)', fontweight='bold')
    ax.set_ylabel('Frequency', fontweight='bold')
    ax.set_title('Weekly Running Volume Distribution', fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)

    # Training hours vs Performance
    ax = axes[1, 0]
    training_perf = data[['training_avg_h_per_wk', 'vo2max']].dropna()
    ax.scatter(training_perf['training_avg_h_per_wk'], training_perf['vo2max'],
              c='darkblue', s=80, alpha=0.6, edgecolors='black')
    ax.set_xlabel('Training Hours per Week', fontweight='bold')
    ax.set_ylabel('VO2max (l/min)', fontweight='bold')
    ax.set_title('Training Volume vs Aerobic Capacity', fontweight='bold')
    ax.grid(True, alpha=0.3)

    # Training period duration
    ax = axes[1, 1]
    period_days = data['training_period_days'].dropna()
    ax.hist(period_days, bins=15, color='purple', edgecolor='black', alpha=0.7)
    ax.axvline(period_days.mean(), color='red', linestyle='--',
              linewidth=2, label=f'Mean: {period_days.mean():.1f} days')
    ax.set_xlabel('Training Period (days)', fontweight='bold')
    ax.set_ylabel('Frequency', fontweight='bold')
    ax.set_title('Training Period Duration Distribution', fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_dir / 'training_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Saved: training_analysis.png")


def create_summary_statistics(data: pd.DataFrame, output_dir: Path):
    """Create summary statistics table."""
    print("📊 Creating summary statistics...")

    summary = data.describe().T
    summary['missing_%'] = (data.isnull().sum() / len(data) * 100)

    # Save to CSV
    summary.to_csv(output_dir / 'summary_statistics.csv')
    print(f"  ✅ Saved: summary_statistics.csv")


def main():
    """Main visualization pipeline."""
    print("🎨 Starting Visualization Pipeline")
    print("=" * 60)

    # Resolve paths relative to project root
    project_root = Path(__file__).parent.parent.resolve()
    data_path = project_root / 'data' / 'synthetic_wellbeing_50.csv'
    output_dir = project_root / 'results' / 'visualizations'

    # Load data
    if not data_path.exists():
        print(f"❌ Error: {data_path} not found!")
        print("   Please run generation.py first to generate synthetic data.")
        return

    print(f"📂 Loading data from: {data_path}")
    data = pd.read_csv(data_path)
    print(f"   ✅ Loaded {len(data)} samples with {len(data.columns)} variables")

    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"📁 Output directory: {output_dir}")
    print()

    # Generate all visualizations
    plot_height_vs_testosterone(data, output_dir)
    plot_distributions(data, output_dir)
    plot_correlation_matrix(data, output_dir)
    plot_performance_relationships(data, output_dir)
    plot_training_intensity_distribution(data, output_dir)
    plot_hrv_analysis(data, output_dir)
    plot_missingness_patterns(data, output_dir)
    plot_bmi_analysis(data, output_dir)
    plot_training_analysis(data, output_dir)
    create_summary_statistics(data, output_dir)

    print()
    print("=" * 60)
    print("✨ Visualization Complete!")
    print(f"📊 All plots saved to: {output_dir}")
    print()
    print("Generated visualizations:")
    for img in sorted(output_dir.glob('*.png')):
        print(f"   📈 {img.name}")


if __name__ == '__main__':
    main()
