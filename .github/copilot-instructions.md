# Swiss Lotto Analysis - Copilot Instructions

## Project Overview
Statistical analysis system for Swiss Lotto (6/42 + 1/6 lucky + 0/9 replay) using historical data to identify patterns and generate optimized number selections.

## Tech Stack
- **Python 3.12** with virtual environment (.venv)
- **Flask 3.1.2** - REST API server (port 5000)
- **NumPy/Pandas/SciPy** - Statistical analysis
- **Selenium 4.39** - Data scraping from swisslos.ch
- **CSV** - Data storage (data/sample_draws.csv)

## Data Format
```csv
Date,N1,N2,N3,N4,N5,N6,Lucky,Replay,Jackpot
2026-01-10,14,24,28,31,37,39,2,3,2700000
```

## Core Rules
1. **Use .venv for all Python operations** - Always activate: `.\.venv\Scripts\python`
2. **Numbers validation**: Main 1-42, Lucky 1-6, Replay 0-9
3. **Statistical methods**: Mean, stddev, frequency, overdue tracking
4. **Pattern detection**: Pairs, triplets, odd/even ratio, high/low split
5. **Exclusion**: No historical winners, no extreme distributions

## Key Files
- **app.py** - Flask server with 7 API endpoints
- **src/scraper.py** - CSV parser and data loader
- **scrape_selenium.py** - Real data fetcher from swisslos.ch
- **setup.py** - Initial setup script
- **data/sample_draws.csv** - Historical draws (5,800+)

## Development Workflow
```powershell
# Activate environment
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run server
.\.venv\Scripts\python app.py

# Scrape real data
.\.venv\Scripts\python scrape_selenium.py
```

## Important Notes
- All statistical calculations use full historical dataset (1970-present)
- JSON responses use convert_to_native() to handle NumPy types
- Date format: YYYY-MM-DD, newest first
- Results always sorted by date descending
- Each lottery draw is independent - statistical analysis identifies patterns but cannot predict random events
