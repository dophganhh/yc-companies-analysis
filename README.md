# Y-Combinator Startup Trends Analysis

## Data Sources

- **Y Combinator companies** — scraped cohort data (`yc_companies_2015_2025.json`) covering 2015–2025
- Yearly statistics exported to `yc_yearly_stats.csv`

## Files

| File | Description |
|------|-------------|
| `data_gathering.py` | Scripts to scrape and collect YC company data |
| `data_visualization.py` | Line and bar chart generation from collected data |
| `batch_analysis.py` | Batch statistical analysis across cohorts |
| `yc_trend_line_chart.png` | YC startup count trend over time (line chart) |
| `yc_trend_bar_chart.png` | YC startup count trend over time (bar chart) |
| `yc_comparative_analysis.png` | Comparative analysis across years |
| `batch_heatmap.png` | Heatmap of batch activity patterns |
| `seasonal_patterns.png` | Seasonal cohort patterns |
| `batch_statistics.csv` | Aggregated batch-level statistics |
| `research_proposal.md` | Full research proposal and theoretical framing |

## Setup

1. Clone the repository
2. Add any required API keys to `all_api_keys.env`
3. Run `data_gathering.py` to collect/refresh data
4. Run `data_visualization.py` to regenerate charts

## References

- [YC Open Source Companies](https://github.com/yc-oss/open-source-companies) — open dataset of Y Combinator-backed open source companies
