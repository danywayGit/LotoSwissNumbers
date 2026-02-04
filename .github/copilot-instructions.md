# Swiss Lotto Analysis - Copilot Instructions

## Project Philosophy
**Minimalist, single-source documentation.** All algorithms, methodology, and usage documented in README.md only. Avoid creating multiple documentation files.

## Project Overview
Statistical analysis system for Swiss Lotto (6/42 + 1/6 lucky + 0/9 replay) using probability theory, pattern detection, and exclusion rules to generate balanced combinations from historical data (1970-present).

## Tech Stack
- **Python 3.12** + virtual environment (.venv)
- **Flask 3.1** - REST API server (port 5000)
- **NumPy/Pandas/SciPy** - Statistical analysis & probability
- **Selenium 4.39** - Web scraping (swisslos.ch)
- **CSV** - Data storage (data/historical_draws.csv)

## Core Algorithms

**Probability Scoring:**
```python
score = 0.30×frequency + 0.20×overdue + 0.25×pairs + 0.15×distribution + 0.10×variance
```

**Pattern Exclusion:**
- Rejects: sequences, progressions, single-decade, extreme clustering/spreading
- Validates: diversity score ≥60, sum within ±2σ, odd/even balance
- Ensures: no historical duplicates, max 3 consecutive, GCD=1

**Generation Strategy:**
- Balanced: hot (3) + cold (2) + overdue (1)
- Smart: uses pairs/triplets, pattern analysis, diversity weighting
- Multi: generates N diverse combinations with validation

## File Structure
```
app.py                   # Flask API server
update_data.py           # Incremental updater (fast, 10-30s)
scrape_selenium.py       # Full scraper (slow, 30-60min, initial only)
config.py                # Thresholds, weights, exclusion rules
src/generator.py         # Combination generation logic
src/statistics.py        # Statistical analysis & scoring
src/patterns.py          # Pattern detection (pairs, triplets)
src/pattern_validator.py # Exclusion rules & diversity scoring
data/historical_draws.csv # All historical data (1,363 draws: 2013-2026)
```

## Development Rules

1. **Always use .venv:** `.\.venv\Scripts\python <script>`
2. **Data updates:** Use `update_data.py` (incremental) unless rebuilding DB
3. **Validation:** All numbers 1-42, Lucky 1-6, Replay 0-9
4. **Statistical:** Full historical dataset, NumPy types → native with convert_to_native()
5. **Date format:** YYYY-MM-DD, sorted newest first
6. **No predictions:** Analysis identifies patterns, does NOT predict random outcomes

## Commands
```powershell
# Setup
.\.venv\Scripts\python setup.py

# Update data (fast)
.\.venv\Scripts\python update_data.py

# Run server
.\.venv\Scripts\python app.py

# Full scrape (initial setup only)
.\.venv\Scripts\python scrape_selenium.py
```

## API Endpoints
- `/` - Dashboard UI
- `/api/statistics` - Full stats (frequency, overdue, distribution)
- `/api/patterns` - Pairs, triplets, clustering
- `/api/scores` - Individual number probability scores (0-100)
- `/api/generate?count=N` - Generate N combinations
- `/api/recent-draws` - Recent history
- `/api/number-details/<n>` - Deep analysis for number N

## Configuration (config.py)
```python
PROBABILITY_WEIGHTS = {'frequency': 0.30, 'overdue': 0.20, ...}
EXCLUSION_RULES = {'max_consecutive': 3, 'stddev_multiplier': 2.0, ...}
OPTIMAL_PATTERNS = {'odd_even': {'3:3': 0.30}, 'high_low': {...}}
```

## Important Notes
- Each draw is independent/random (statistical analysis ≠ prediction)
- System identifies trends, calculates probabilities, excludes unrealistic patterns
- Diversity score: 60-100 valid, <60 rejected
- Sum range: 90-168 (mean±2σ)
- Update schedule: Thu/Sun after Wed/Sat draws

## Documentation Policy
**Keep README.md as single source of truth.** When users ask about algorithms, methodology, or usage, refer to and update README.md only. Avoid creating separate documentation files for features.
