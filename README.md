# 🎱 Swiss Lotto Statistical Analysis

Statistical analysis system for Swiss Lotto (6/42 + 1/6 lucky + 0/9 replay) using historical data to identify patterns and generate optimized number selections.

## Features

- **Statistical Analysis**: Frequency, hot/cold/overdue numbers, distribution patterns
- **Pattern Detection**: Pairs, triplets, odd/even ratios, clustering
- **Smart Generation**: Balanced combinations with exclusion rules
- **Web Dashboard**: Real-time statistics and visualization
- **Data Scraping**: Automated fetching from swisslos.ch

## Quick Start

```powershell
# Setup
.\.venv\Scripts\python setup.py

# Run server (http://localhost:5000)
.\.venv\Scripts\python app.py

# Scrape real data (optional)
.\.venv\Scripts\python scrape_selenium.py
```

## Swiss Lotto Format

- **Main Numbers**: 6 from 1-42
- **Lucky Number**: 1 from 1-6  
- **Replay Number**: 1 from 0-9
- **Draws**: Wednesday & Saturday
- **Historical Data**: 1970-present (5,800+ draws)

## API Endpoints

- `GET /` - Statistics dashboard
- `GET /api/statistics` - Full statistical analysis
- `GET /api/patterns` - Pattern detection results
- `GET /api/scores` - Number probability scores
- `GET /api/generate` - Generate optimized combinations
- `GET /api/recent-draws` - Recent draw history
- `GET /api/number-details/<n>` - Individual number analysis

## Tech Stack

- Python 3.12 + Flask
- NumPy, Pandas, SciPy
- Selenium + BeautifulSoup
- CSV data storage

## Data Structure

```csv
Date,N1,N2,N3,N4,N5,N6,Lucky,Replay,Jackpot
2026-01-10,14,24,28,31,37,39,2,3,2700000
```

## License

MIT

---

⚠️ **Disclaimer**: Each lottery draw is independent and random. Statistical analysis identifies patterns but cannot predict outcomes.
