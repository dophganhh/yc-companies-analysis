"""
Batch-based analysis for Y Combinator companies
Analyzes Winter vs Summer batch patterns and trends
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict
import os


def load_companies_data(json_file='yc_companies_2015_2025.json'):
    """Load the detailed companies data from JSON"""
    if not os.path.exists(json_file):
        raise FileNotFoundError(f"Data file not found: {json_file}")

    with open(json_file, 'r') as f:
        companies = json.load(f)

    print(f"Loaded {len(companies)} companies")
    return companies


def parse_batch_info(batch_name):
    """
    Parse batch name to extract season and year
    e.g., 'W15' -> ('Winter', 2015), 'S21' -> ('Summer', 2021)
    """
    if not batch_name or len(batch_name) < 2:
        return None, None

    season_code = batch_name[0].upper()
    season_map = {
        'W': 'Winter',
        'S': 'Summer',
        'F': 'Fall'  # Some older batches might have Fall
    }
    season = season_map.get(season_code, 'Unknown')

    try:
        year_suffix = batch_name[-2:]
        year_num = int(year_suffix)
        if year_num >= 0 and year_num <= 39:
            full_year = 2000 + year_num
        else:
            full_year = 1900 + year_num
        return season, full_year
    except (ValueError, IndexError):
        return season, None


def analyze_batch_patterns(companies):
    """Analyze batch patterns and trends"""
    print("\n" + "=" * 60)
    print("BATCH PATTERN ANALYSIS")
    print("=" * 60)

    batch_data = defaultdict(lambda: {
        'count': 0,
        'season': None,
        'year': None,
        'companies': []
    })

    season_totals = defaultdict(int)
    yearly_season_data = defaultdict(lambda: {'Winter': 0, 'Summer': 0, 'Fall': 0})

    for company in companies:
        batch = company.get('batch', '')
        season, year = parse_batch_info(batch)

        if season and year:
            batch_data[batch]['count'] += 1
            batch_data[batch]['season'] = season
            batch_data[batch]['year'] = year
            batch_data[batch]['companies'].append(company['name'])

            season_totals[season] += 1
            yearly_season_data[year][season] += 1

    # Convert to DataFrame for easier analysis
    batch_list = []
    for batch_name, data in batch_data.items():
        batch_list.append({
            'batch': batch_name,
            'season': data['season'],
            'year': data['year'],
            'count': data['count']
        })

    df = pd.DataFrame(batch_list).sort_values(['year', 'season'])

    return df, season_totals, yearly_season_data


def print_batch_statistics(df, season_totals):
    """Print statistical summary of batch data"""
    print("\n" + "=" * 60)
    print("BATCH STATISTICS")
    print("=" * 60)

    print("\nOverall Totals by Season:")
    for season, count in sorted(season_totals.items()):
        print(f"  {season}: {count} companies")

    print(f"\nAverage Batch Sizes:")
    for season in df['season'].unique():
        if season != 'Unknown':
            avg = df[df['season'] == season]['count'].mean()
            print(f"  {season}: {avg:.1f} companies/batch")

    # Pre vs Post AI analysis by season
    print("\n" + "=" * 60)
    print("AI IMPACT BY SEASON")
    print("=" * 60)

    # Pre-GitHub Copilot (before 2021)
    pre_copilot = df[df['year'] < 2021]
    post_copilot = df[df['year'] >= 2021]

    print("\nPre-GitHub Copilot (2015-2020):")
    for season in ['Winter', 'Summer']:
        season_data = pre_copilot[pre_copilot['season'] == season]
        if not season_data.empty:
            avg = season_data['count'].mean()
            print(f"  {season} avg: {avg:.1f} companies/batch")

    print("\nPost-GitHub Copilot (2021-2025):")
    for season in ['Winter', 'Summer']:
        season_data = post_copilot[post_copilot['season'] == season]
        if not season_data.empty:
            avg = season_data['count'].mean()
            print(f"  {season} avg: {avg:.1f} companies/batch")

    # Calculate growth by season
    print("\nGrowth by Season:")
    for season in ['Winter', 'Summer']:
        pre_avg = pre_copilot[pre_copilot['season'] == season]['count'].mean()
        post_avg = post_copilot[post_copilot['season'] == season]['count'].mean()
        growth = ((post_avg - pre_avg) / pre_avg) * 100
        print(f"  {season}: +{growth:.1f}%")

    # Largest batches
    print("\n" + "=" * 60)
    print("TOP 10 LARGEST BATCHES")
    print("=" * 60)
    top_batches = df.nlargest(10, 'count')[['batch', 'season', 'year', 'count']]
    print(top_batches.to_string(index=False))


def create_batch_comparison_chart(df, output_file='batch_comparison.png'):
    """Create visualizations comparing Winter vs Summer batches"""
    print("\n" + "=" * 60)
    print("GENERATING BATCH VISUALIZATIONS")
    print("=" * 60)
    print("\nCreating batch comparison chart...")

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 12))

    # Chart 1: Winter vs Summer trends over time
    winter_data = df[df['season'] == 'Winter'].sort_values('year')
    summer_data = df[df['season'] == 'Summer'].sort_values('year')

    # Create x-axis positions for batches
    years = sorted(df['year'].unique())
    x_winter = []
    y_winter = []
    x_summer = []
    y_summer = []

    for year in years:
        winter_batch = winter_data[winter_data['year'] == year]
        summer_batch = summer_data[summer_data['year'] == year]

        if not winter_batch.empty:
            x_winter.append(year - 0.2)  # Offset for visual separation
            y_winter.append(winter_batch['count'].values[0])

        if not summer_batch.empty:
            x_summer.append(year + 0.2)  # Offset for visual separation
            y_summer.append(summer_batch['count'].values[0])

    # Plot lines and markers
    ax1.plot(x_winter, y_winter, marker='o', linewidth=2.5, markersize=8,
            color='#2196F3', label='Winter Batch', linestyle='-', zorder=3)
    ax1.plot(x_summer, y_summer, marker='s', linewidth=2.5, markersize=8,
            color='#FF9800', label='Summer Batch', linestyle='-', zorder=3)

    # Add AI milestone markers
    ax1.axvline(x=2021, color='#4CAF50', linestyle='--', linewidth=2,
               alpha=0.7, label='GitHub Copilot (2021)', zorder=2)
    ax1.axvline(x=2022, color='#9C27B0', linestyle='--', linewidth=2,
               alpha=0.7, label='ChatGPT (2022)', zorder=2)

    ax1.set_xlabel('Year', fontsize=13, fontweight='bold')
    ax1.set_ylabel('Number of Companies', fontsize=13, fontweight='bold')
    ax1.set_title('Winter vs Summer Batch Trends (2015-2025)', fontsize=15, fontweight='bold', pad=15)
    ax1.legend(loc='upper left', fontsize=11)
    ax1.grid(True, alpha=0.3)
    ax1.set_xticks(years)
    ax1.set_xticklabels(years, rotation=45)

    # Chart 2: Grouped bar chart by year
    width = 0.35
    x_pos = np.arange(len(years))

    winter_counts = [winter_data[winter_data['year'] == year]['count'].values[0]
                     if not winter_data[winter_data['year'] == year].empty else 0
                     for year in years]
    summer_counts = [summer_data[summer_data['year'] == year]['count'].values[0]
                     if not summer_data[summer_data['year'] == year].empty else 0
                     for year in years]

    bars1 = ax2.bar(x_pos - width/2, winter_counts, width,
                    label='Winter', color='#2196F3', edgecolor='black', linewidth=1)
    bars2 = ax2.bar(x_pos + width/2, summer_counts, width,
                    label='Summer', color='#FF9800', edgecolor='black', linewidth=1)

    # Add value labels on bars
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                        f'{int(height)}',
                        ha='center', va='bottom', fontsize=9, fontweight='bold')

    # Add AI milestone markers
    copilot_idx = years.index(2021)
    chatgpt_idx = years.index(2022)

    ax2.axvline(x=copilot_idx, color='#4CAF50', linestyle='--',
               linewidth=2, alpha=0.7)
    ax2.text(copilot_idx, ax2.get_ylim()[1] * 0.95, 'Copilot',
            ha='center', fontsize=10, fontweight='bold', color='#4CAF50')

    ax2.axvline(x=chatgpt_idx, color='#9C27B0', linestyle='--',
               linewidth=2, alpha=0.7)
    ax2.text(chatgpt_idx, ax2.get_ylim()[1] * 0.95, 'ChatGPT',
            ha='center', fontsize=10, fontweight='bold', color='#9C27B0')

    ax2.set_xlabel('Year', fontsize=13, fontweight='bold')
    ax2.set_ylabel('Number of Companies', fontsize=13, fontweight='bold')
    ax2.set_title('Batch Size Comparison: Winter vs Summer', fontsize=15, fontweight='bold', pad=15)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(years, rotation=45)
    ax2.legend(loc='upper left', fontsize=11)
    ax2.grid(True, alpha=0.3, axis='y')

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Batch comparison chart saved to: {output_file}")

    return fig


def create_seasonal_pattern_chart(df, output_file='seasonal_patterns.png'):
    """Create chart showing seasonal patterns and preferences"""
    print("\nCreating seasonal pattern analysis...")

    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))

    # Chart 1: Pie chart of overall distribution
    season_counts = df.groupby('season')['count'].sum()
    colors = {'Winter': '#2196F3', 'Summer': '#FF9800', 'Fall': '#4CAF50'}
    pie_colors = [colors.get(s, '#999999') for s in season_counts.index]

    ax1.pie(season_counts.values, labels=season_counts.index, autopct='%1.1f%%',
           colors=pie_colors, startangle=90, textprops={'fontsize': 12, 'fontweight': 'bold'})
    ax1.set_title('Overall Distribution: Winter vs Summer', fontsize=14, fontweight='bold', pad=15)

    # Chart 2: Average batch size over time (3-year rolling average)
    years = sorted(df['year'].unique())
    winter_rolling = []
    summer_rolling = []

    for i, year in enumerate(years):
        if i >= 2:  # Need at least 3 years for rolling average
            year_range = years[i-2:i+1]
            winter_avg = df[(df['year'].isin(year_range)) & (df['season'] == 'Winter')]['count'].mean()
            summer_avg = df[(df['year'].isin(year_range)) & (df['season'] == 'Summer')]['count'].mean()
            winter_rolling.append(winter_avg)
            summer_rolling.append(summer_avg)
        else:
            winter_rolling.append(np.nan)
            summer_rolling.append(np.nan)

    ax2.plot(years, winter_rolling, marker='o', linewidth=2.5, markersize=7,
            color='#2196F3', label='Winter (3-yr avg)')
    ax2.plot(years, summer_rolling, marker='s', linewidth=2.5, markersize=7,
            color='#FF9800', label='Summer (3-yr avg)')

    ax2.axvline(x=2021, color='#4CAF50', linestyle='--', linewidth=1.5, alpha=0.6)
    ax2.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Avg Companies (3-year rolling)', fontsize=12, fontweight='bold')
    ax2.set_title('Smoothed Trends (3-Year Rolling Average)', fontsize=14, fontweight='bold', pad=15)
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3)
    ax2.set_xticks(years)
    ax2.set_xticklabels(years, rotation=45)

    # Chart 3: Pre vs Post AI comparison by season
    periods = ['Pre-AI\n(2015-2020)', 'Post-AI\n(2021-2025)']
    pre_winter = df[(df['year'] < 2021) & (df['season'] == 'Winter')]['count'].mean()
    post_winter = df[(df['year'] >= 2021) & (df['season'] == 'Winter')]['count'].mean()
    pre_summer = df[(df['year'] < 2021) & (df['season'] == 'Summer')]['count'].mean()
    post_summer = df[(df['year'] >= 2021) & (df['season'] == 'Summer')]['count'].mean()

    x = np.arange(len(periods))
    width = 0.35

    bars1 = ax3.bar(x - width/2, [pre_winter, post_winter], width,
                    label='Winter', color='#2196F3', edgecolor='black')
    bars2 = ax3.bar(x + width/2, [pre_summer, post_summer], width,
                    label='Summer', color='#FF9800', edgecolor='black')

    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.0f}',
                    ha='center', va='bottom', fontsize=11, fontweight='bold')

    ax3.set_ylabel('Avg Companies per Batch', fontsize=12, fontweight='bold')
    ax3.set_title('Pre-AI vs Post-AI: Average Batch Size', fontsize=14, fontweight='bold', pad=15)
    ax3.set_xticks(x)
    ax3.set_xticklabels(periods)
    ax3.legend(fontsize=11)
    ax3.grid(True, alpha=0.3, axis='y')

    # Chart 4: Year-over-year growth by season
    winter_df = df[df['season'] == 'Winter'].sort_values('year')
    summer_df = df[df['season'] == 'Summer'].sort_values('year')

    winter_growth = winter_df['count'].pct_change() * 100
    summer_growth = summer_df['count'].pct_change() * 100

    winter_years = winter_df['year'].values[1:]  # Skip first year (no prior year)
    summer_years = summer_df['year'].values[1:]

    ax4.plot(winter_years, winter_growth.values[1:], marker='o', linewidth=2,
            markersize=7, color='#2196F3', label='Winter YoY Growth')
    ax4.plot(summer_years, summer_growth.values[1:], marker='s', linewidth=2,
            markersize=7, color='#FF9800', label='Summer YoY Growth')

    ax4.axhline(y=0, color='black', linestyle='-', linewidth=1, alpha=0.3)
    ax4.axvline(x=2021, color='#4CAF50', linestyle='--', linewidth=1.5,
               alpha=0.6, label='Copilot Launch')

    ax4.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax4.set_ylabel('Year-over-Year Growth (%)', fontsize=12, fontweight='bold')
    ax4.set_title('Batch Growth Rate by Season', fontsize=14, fontweight='bold', pad=15)
    ax4.legend(fontsize=10)
    ax4.grid(True, alpha=0.3)
    ax4.set_xticks(range(min(int(min(winter_years)), int(min(summer_years))),
                         max(int(max(winter_years)), int(max(summer_years))) + 1))
    ax4.set_xticklabels(ax4.get_xticks(), rotation=45)

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Seasonal patterns chart saved to: {output_file}")

    return fig


def create_batch_heatmap(df, output_file='batch_heatmap.png'):
    """Create a heatmap showing batch sizes over years"""
    print("\nCreating batch heatmap...")

    fig, ax = plt.subplots(figsize=(14, 8))

    # Prepare data for heatmap
    years = sorted(df['year'].unique())
    seasons = ['Winter', 'Summer']

    heatmap_data = []
    for season in seasons:
        row = []
        for year in years:
            batch_data = df[(df['year'] == year) & (df['season'] == season)]
            if not batch_data.empty:
                row.append(batch_data['count'].values[0])
            else:
                row.append(0)
        heatmap_data.append(row)

    heatmap_data = np.array(heatmap_data)

    # Create heatmap
    im = ax.imshow(heatmap_data, cmap='YlOrRd', aspect='auto')

    # Set ticks and labels
    ax.set_xticks(np.arange(len(years)))
    ax.set_yticks(np.arange(len(seasons)))
    ax.set_xticklabels(years, rotation=45)
    ax.set_yticklabels(seasons)

    # Add colorbar
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label('Number of Companies', fontsize=12, fontweight='bold')

    # Add text annotations
    for i in range(len(seasons)):
        for j in range(len(years)):
            value = heatmap_data[i, j]
            if value > 0:
                text = ax.text(j, i, f'{int(value)}',
                             ha="center", va="center", color="black" if value < 400 else "white",
                             fontsize=11, fontweight='bold')

    # Add AI milestone markers
    copilot_idx = years.index(2021)
    chatgpt_idx = years.index(2022)

    ax.axvline(x=copilot_idx - 0.5, color='#4CAF50', linestyle='--',
              linewidth=3, alpha=0.8)
    ax.axvline(x=chatgpt_idx - 0.5, color='#9C27B0', linestyle='--',
              linewidth=3, alpha=0.8)

    # Add labels at the top
    ax.text(copilot_idx, -0.7, 'Copilot', ha='center', fontsize=10,
           fontweight='bold', color='#4CAF50')
    ax.text(chatgpt_idx, -0.7, 'ChatGPT', ha='center', fontsize=10,
           fontweight='bold', color='#9C27B0')

    ax.set_title('YC Batch Size Heatmap (2015-2025)\nDarker = More Companies',
                fontsize=15, fontweight='bold', pad=20)
    ax.set_xlabel('Year', fontsize=13, fontweight='bold')
    ax.set_ylabel('Batch Season', fontsize=13, fontweight='bold')

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Batch heatmap saved to: {output_file}")

    return fig


def main():
    """Main execution function"""
    print("=" * 60)
    print("Y Combinator Batch Analysis")
    print("=" * 60)

    # Load data
    companies = load_companies_data()

    # Analyze batch patterns
    df, season_totals, yearly_season_data = analyze_batch_patterns(companies)

    # Print statistics
    print_batch_statistics(df, season_totals)

    # Create visualizations
    create_batch_comparison_chart(df)
    create_seasonal_pattern_chart(df)
    create_batch_heatmap(df)

    # Save batch data to CSV
    df.to_csv('batch_statistics.csv', index=False)
    print(f"\nBatch statistics saved to: batch_statistics.csv")

    print("\n" + "=" * 60)
    print("Batch analysis complete!")
    print("=" * 60)
    print("\nGenerated files:")
    print("  1. batch_comparison.png - Winter vs Summer trends")
    print("  2. seasonal_patterns.png - Detailed seasonal analysis")
    print("  3. batch_heatmap.png - Visual heatmap of batch sizes")
    print("  4. batch_statistics.csv - Raw batch statistics")


if __name__ == "__main__":
    main()
