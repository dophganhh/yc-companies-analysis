"""
Data visualization script for Y Combinator companies analysis
Creates line and bar charts showing trends with AI milestone markers
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
import numpy as np
import os


# AI milestones to mark on charts
AI_MILESTONES = [
    {
        'date': datetime(2021, 6, 29),
        'label': 'GitHub Copilot\n(June 2021)',
        'color': '#4CAF50',
        'year': 2021
    },
    {
        'date': datetime(2022, 11, 30),
        'label': 'ChatGPT\n(Nov 2022)',
        'color': '#FF9800',
        'year': 2022
    }
]


def load_data(csv_file='yc_yearly_stats.csv'):
    """Load the processed YC data from CSV"""
    if not os.path.exists(csv_file):
        raise FileNotFoundError(f"Data file not found: {csv_file}")

    df = pd.read_csv(csv_file)
    print(f"Loaded data: {len(df)} years of YC companies")
    return df


def create_line_chart(df, output_file='yc_trend_line_chart.png'):
    """
    Create a line chart showing YC company count trend over time
    with AI milestone markers
    """
    print("\nCreating line chart...")

    # Set up the figure with a nice style
    plt.style.use('seaborn-v0_8-darkgrid')
    fig, ax = plt.subplots(figsize=(14, 8))

    # Plot the main trend line
    ax.plot(df['year'], df['company_count'],
            marker='o', linewidth=3, markersize=8,
            color='#2196F3', label='YC Companies per Year',
            zorder=3)

    # Add value labels on each point
    for idx, row in df.iterrows():
        ax.annotate(f"{int(row['company_count'])}",
                   (row['year'], row['company_count']),
                   textcoords="offset points",
                   xytext=(0, 10),
                   ha='center',
                   fontsize=9,
                   fontweight='bold')

    # Add vertical lines for AI milestones
    for milestone in AI_MILESTONES:
        year = milestone['year']
        year_data = df[df['year'] == year]
        if not year_data.empty:
            ax.axvline(x=year, color=milestone['color'],
                      linestyle='--', linewidth=2, alpha=0.7,
                      label=milestone['label'].replace('\n', ' '),
                      zorder=2)

    # Styling
    ax.set_xlabel('Year', fontsize=14, fontweight='bold')
    ax.set_ylabel('Number of YC Companies', fontsize=14, fontweight='bold')
    ax.set_title('Y Combinator Companies (2015-2025)\nTrend Analysis with AI Milestone Markers',
                fontsize=16, fontweight='bold', pad=20)

    # Set x-axis to show all years
    ax.set_xticks(df['year'])
    ax.set_xticklabels(df['year'], rotation=45)

    # Add grid
    ax.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)

    # Add legend
    ax.legend(loc='upper left', fontsize=11, framealpha=0.9)

    # Adjust layout and save
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Line chart saved to: {output_file}")

    return fig


def create_bar_chart(df, output_file='yc_trend_bar_chart.png'):
    """
    Create a bar chart showing YC company counts by year
    with different colors for pre/post AI milestones
    """
    print("\nCreating bar chart...")

    # Set up the figure
    plt.style.use('seaborn-v0_8-darkgrid')
    fig, ax = plt.subplots(figsize=(14, 8))

    # Color bars based on AI milestone periods
    colors = []
    for year in df['year']:
        if year < 2021:
            colors.append('#90CAF9')  # Light blue - pre-Copilot
        elif year == 2021:
            colors.append('#4CAF50')  # Green - Copilot year
        elif year == 2022:
            colors.append('#FF9800')  # Orange - ChatGPT year
        else:
            colors.append('#2196F3')  # Blue - post-AI era

    # Create bars
    bars = ax.bar(df['year'], df['company_count'],
                  color=colors, edgecolor='black', linewidth=1.5,
                  alpha=0.8)

    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
               f'{int(height)}',
               ha='center', va='bottom',
               fontsize=10, fontweight='bold')

    # Calculate year-over-year growth
    df['yoy_growth'] = df['company_count'].pct_change() * 100

    # Add growth rate annotations for key years
    for idx, row in df.iterrows():
        if idx > 0 and not pd.isna(row['yoy_growth']):
            growth = row['yoy_growth']
            if abs(growth) > 20:  # Only show significant changes
                color = 'green' if growth > 0 else 'red'
                ax.annotate(f'{growth:+.0f}%',
                          xy=(row['year'], row['company_count']),
                          xytext=(0, -25),
                          textcoords='offset points',
                          ha='center',
                          fontsize=8,
                          color=color,
                          fontweight='bold')

    # Styling
    ax.set_xlabel('Year', fontsize=14, fontweight='bold')
    ax.set_ylabel('Number of YC Companies', fontsize=14, fontweight='bold')
    ax.set_title('Y Combinator Companies by Year (2015-2025)\nColor-coded by AI Milestone Periods',
                fontsize=16, fontweight='bold', pad=20)

    # Set x-axis
    ax.set_xticks(df['year'])
    ax.set_xticklabels(df['year'], rotation=45)

    # Add legend for color coding
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='#90CAF9', edgecolor='black', label='Pre-GitHub Copilot (<2021)'),
        Patch(facecolor='#4CAF50', edgecolor='black', label='GitHub Copilot Launch (2021)'),
        Patch(facecolor='#FF9800', edgecolor='black', label='ChatGPT Launch (2022)'),
        Patch(facecolor='#2196F3', edgecolor='black', label='Post-AI Era (2023+)')
    ]
    ax.legend(handles=legend_elements, loc='upper left', fontsize=10, framealpha=0.9)

    # Add grid
    ax.grid(True, alpha=0.3, axis='y', linestyle='-', linewidth=0.5)

    # Adjust layout and save
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Bar chart saved to: {output_file}")

    return fig


def create_comparative_analysis(df, output_file='yc_comparative_analysis.png'):
    """
    Create a comparative analysis showing pre-AI vs post-AI periods
    """
    print("\nCreating comparative analysis...")

    # Calculate averages for different periods
    pre_copilot = df[df['year'] < 2021]['company_count'].mean()
    post_copilot = df[df['year'] >= 2021]['company_count'].mean()
    pre_chatgpt = df[df['year'] < 2023]['company_count'].mean()
    post_chatgpt = df[df['year'] >= 2023]['company_count'].mean()

    # Set up the figure with subplots
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

    # Subplot 1: Line chart with period averages
    ax1.plot(df['year'], df['company_count'],
            marker='o', linewidth=3, markersize=8,
            color='#2196F3', label='Actual Count', zorder=3)

    # Add average lines
    ax1.axhline(y=pre_copilot, xmin=0, xmax=0.55,
               color='#90CAF9', linestyle='--', linewidth=2,
               label=f'Pre-Copilot Avg: {pre_copilot:.0f}')
    ax1.axhline(y=post_copilot, xmin=0.55, xmax=1,
               color='#4CAF50', linestyle='--', linewidth=2,
               label=f'Post-Copilot Avg: {post_copilot:.0f}')

    # Mark milestones
    ax1.axvline(x=2021, color='#4CAF50', linestyle=':', linewidth=2, alpha=0.7)
    ax1.text(2021, ax1.get_ylim()[1] * 0.95, 'Copilot',
            ha='center', fontsize=10, fontweight='bold', color='#4CAF50')

    ax1.axvline(x=2022, color='#FF9800', linestyle=':', linewidth=2, alpha=0.7)
    ax1.text(2022, ax1.get_ylim()[1] * 0.95, 'ChatGPT',
            ha='center', fontsize=10, fontweight='bold', color='#FF9800')

    ax1.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Number of Companies', fontsize=12, fontweight='bold')
    ax1.set_title('YC Company Trend with Period Averages', fontsize=14, fontweight='bold')
    ax1.legend(loc='upper left', fontsize=10)
    ax1.grid(True, alpha=0.3)
    ax1.set_xticks(df['year'])
    ax1.set_xticklabels(df['year'], rotation=45)

    # Subplot 2: Comparison bars
    periods = ['Pre-Copilot\n(2015-2020)', 'Post-Copilot\n(2021-2025)',
               'Pre-ChatGPT\n(2015-2022)', 'Post-ChatGPT\n(2023-2025)']
    averages = [pre_copilot, post_copilot, pre_chatgpt, post_chatgpt]
    colors_comparison = ['#90CAF9', '#4CAF50', '#FFC107', '#FF9800']

    bars = ax2.bar(periods, averages, color=colors_comparison,
                   edgecolor='black', linewidth=1.5, alpha=0.8)

    # Add value labels
    for bar in bars:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.0f}',
                ha='center', va='bottom',
                fontsize=12, fontweight='bold')

    # Calculate percentage increases
    copilot_increase = ((post_copilot - pre_copilot) / pre_copilot) * 100
    chatgpt_increase = ((post_chatgpt - pre_chatgpt) / pre_chatgpt) * 100

    ax2.set_ylabel('Average Companies per Year', fontsize=12, fontweight='bold')
    ax2.set_title(f'Period Comparisons\nCopilot Impact: +{copilot_increase:.1f}% | ChatGPT Impact: +{chatgpt_increase:.1f}%',
                 fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3, axis='y')

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Comparative analysis saved to: {output_file}")

    return fig


def print_statistical_summary(df):
    """Print statistical summary of the data"""
    print("\n" + "=" * 60)
    print("STATISTICAL SUMMARY")
    print("=" * 60)

    # Overall statistics
    total_companies = df['company_count'].sum()
    avg_per_year = df['company_count'].mean()

    print(f"\nOverall (2015-2025):")
    print(f"  Total companies: {total_companies}")
    print(f"  Average per year: {avg_per_year:.1f}")
    print(f"  Peak year: {df.loc[df['company_count'].idxmax(), 'year']} ({df['company_count'].max()} companies)")
    print(f"  Lowest year: {df.loc[df['company_count'].idxmin(), 'year']} ({df['company_count'].min()} companies)")

    # Pre vs Post GitHub Copilot
    pre_copilot = df[df['year'] < 2021]
    post_copilot = df[df['year'] >= 2021]

    print(f"\nPre-GitHub Copilot (2015-2020):")
    print(f"  Average: {pre_copilot['company_count'].mean():.1f} companies/year")
    print(f"  Total: {pre_copilot['company_count'].sum()} companies")

    print(f"\nPost-GitHub Copilot (2021-2025):")
    print(f"  Average: {post_copilot['company_count'].mean():.1f} companies/year")
    print(f"  Total: {post_copilot['company_count'].sum()} companies")
    print(f"  Growth: +{((post_copilot['company_count'].mean() / pre_copilot['company_count'].mean() - 1) * 100):.1f}%")

    # Pre vs Post ChatGPT
    pre_chatgpt = df[df['year'] < 2023]
    post_chatgpt = df[df['year'] >= 2023]

    print(f"\nPre-ChatGPT (2015-2022):")
    print(f"  Average: {pre_chatgpt['company_count'].mean():.1f} companies/year")

    print(f"\nPost-ChatGPT (2023-2025):")
    print(f"  Average: {post_chatgpt['company_count'].mean():.1f} companies/year")
    print(f"  Growth: +{((post_chatgpt['company_count'].mean() / pre_chatgpt['company_count'].mean() - 1) * 100):.1f}%")

    print("\n" + "=" * 60)


def main():
    """Main execution function"""
    print("=" * 60)
    print("Y Combinator Data Visualization")
    print("=" * 60)

    # Load data
    df = load_data()

    # Print statistical summary
    print_statistical_summary(df)

    # Create visualizations
    print("\n" + "=" * 60)
    print("GENERATING VISUALIZATIONS")
    print("=" * 60)

    create_line_chart(df)
    create_bar_chart(df)
    create_comparative_analysis(df)

    print("\n" + "=" * 60)
    print("Visualization complete!")
    print("=" * 60)
    print("\nGenerated files:")
    print("  1. yc_trend_line_chart.png - Line chart with AI milestones")
    print("  2. yc_trend_bar_chart.png - Bar chart color-coded by period")
    print("  3. yc_comparative_analysis.png - Comparative analysis of periods")


if __name__ == "__main__":
    main()
