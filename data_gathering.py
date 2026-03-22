"""
Data gathering script for Y Combinator companies (2015-2025)
Fetches data from YC-OSS API and processes it for analysis
"""

import requests
import json
import pandas as pd
from datetime import datetime
from collections import defaultdict
import os


def fetch_yc_companies():
    """Fetch all Y Combinator companies from the YC-OSS API"""
    print("Fetching Y Combinator companies data...")
    url = "https://yc-oss.github.io/api/companies/all.json"

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.json()
        print(f"Successfully fetched data for {len(data)} companies")
        return data
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data: {e}")
        return None


def parse_batch_year(batch_name):
    """
    Parse year from batch name (e.g., 'W15' -> 2015, 'S21' -> 2021)
    W = Winter, S = Summer, format is [Season][YY]
    """
    if not batch_name or len(batch_name) < 2:
        return None

    try:
        # Extract the numeric part (last 2 digits)
        year_suffix = batch_name[-2:]
        year_num = int(year_suffix)

        # Convert 2-digit year to 4-digit year
        # Assuming years 00-39 are 2000s, 40-99 are 1900s
        if year_num >= 0 and year_num <= 39:
            full_year = 2000 + year_num
        else:
            full_year = 1900 + year_num

        return full_year
    except (ValueError, IndexError):
        return None


def process_companies_data(companies_data, start_year=2015, end_year=2025):
    """
    Process YC companies data and extract relevant metrics for analysis
    """
    print(f"\nProcessing companies from {start_year} to {end_year}...")

    companies_by_year = defaultdict(list)
    yearly_stats = defaultdict(lambda: {'count': 0, 'total_funding': 0, 'companies': []})

    all_companies = []

    for company in companies_data:
        batch_name = company.get('batch', '')
        year = parse_batch_year(batch_name)

        if year is None or year < start_year or year > end_year:
            continue

        company_info = {
            'name': company.get('name', 'Unknown'),
            'batch': batch_name,
            'year': year,
            'description': company.get('description', ''),
            'website': company.get('website', ''),
            'all_locations': company.get('all_locations', ''),
            'long_description': company.get('long_description', ''),
            # Note: The YC API doesn't always have funding data
            # We'll mark it as unavailable
            'funding_available': False
        }

        all_companies.append(company_info)
        companies_by_year[year].append(company_info)
        yearly_stats[year]['count'] += 1
        yearly_stats[year]['companies'].append(company['name'])

    print(f"Total companies processed: {len(all_companies)}")
    print("\nYearly breakdown:")
    for year in sorted(yearly_stats.keys()):
        print(f"  {year}: {yearly_stats[year]['count']} companies")

    return all_companies, yearly_stats


def save_data(all_companies, yearly_stats, output_dir='.'):
    """Save processed data to JSON and CSV files"""
    print("\nSaving data...")

    # Save all companies to JSON
    companies_file = os.path.join(output_dir, 'yc_companies_2015_2025.json')
    with open(companies_file, 'w') as f:
        json.dump(all_companies, f, indent=2)
    print(f"Saved detailed companies data to {companies_file}")

    # Create DataFrame for yearly statistics
    yearly_data = []
    for year in sorted(yearly_stats.keys()):
        yearly_data.append({
            'year': year,
            'company_count': yearly_stats[year]['count'],
            'total_funding': yearly_stats[year]['total_funding']  # Will be 0 for now
        })

    df = pd.DataFrame(yearly_data)

    # Save to CSV
    csv_file = os.path.join(output_dir, 'yc_yearly_stats.csv')
    df.to_csv(csv_file, index=False)
    print(f"Saved yearly statistics to {csv_file}")

    return df


def main():
    """Main execution function"""
    print("=" * 60)
    print("Y Combinator Data Gathering (2015-2025)")
    print("=" * 60)

    # Fetch data
    companies_data = fetch_yc_companies()

    if companies_data is None:
        print("Failed to fetch data. Exiting.")
        return

    # Process data
    all_companies, yearly_stats = process_companies_data(companies_data)

    # Save data
    df = save_data(all_companies, yearly_stats)

    print("\n" + "=" * 60)
    print("Data gathering complete!")
    print("=" * 60)
    print("\nSummary statistics:")
    print(df.to_string(index=False))
    print("\nNote: Funding data is not available through the YC-OSS API.")
    print("For funding information, you may need to use Crunchbase or similar services.")


if __name__ == "__main__":
    main()
