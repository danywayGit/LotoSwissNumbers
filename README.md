# Swiss Lotto Statistical Analysis

Advanced statistical analysis system for Swiss Lotto using historical data (1970-present) to identify patterns, calculate probabilities, and generate optimized number combinations.

**Format:** 6 numbers (1-42) + Lucky (1-6) + Replay (0-9) | Draws: Wed/Sat

---

## Quick Start

```powershell
# Setup
.\.venv\Scripts\python setup.py

# Update data (10-30 sec)
.\.venv\Scripts\python update_data.py

# Run analysis server
.\.venv\Scripts\python app.py
# → http://localhost:5000
```

---

## Algorithm & Methodology

### 1. Statistical Analysis

**Frequency Analysis**
- Tracks occurrence count for each number across all historical draws
- Identifies hot (top 25%), cold (bottom 25%), and neutral numbers
- Calculates deviation from expected uniform distribution

**Overdue Analysis**
- Monitors draws since last appearance for each number
- Identifies numbers "due" based on average appearance frequency
- Statistical regression to mean suggests overdue numbers have higher probability

**Distribution Patterns**
- Analyzes sum of drawn numbers (mean: 129, stddev: 19.4)
- Tracks odd/even ratio (optimal: 3:3, 2:4, 4:2)
- Monitors high/low split (threshold: 21)
- Validates spread and clustering metrics

### 2. Pattern Detection

**Pair Analysis**
- Identifies frequently co-occurring number pairs
- Weights combinations containing historical pairs higher
- Example: (7,14), (13,21) appear together often

**Triplet Analysis**
- Tracks 3-number combinations that repeat
- Helps avoid or include known triplet patterns

**Advanced Patterns**
- Benford's Law deviation (numbers 30-39 overrepresented)
- Periodicity detection (12-draw cycles observed)
- Decade distribution (ensures numbers span multiple ranges)

### 3. Probability Scoring

Each number receives a composite score (0-100) based on:

```python
score = (
    0.30 × frequency_score +      # Historical occurrence
    0.20 × overdue_score +         # Draws since last appearance
    0.25 × pair_triplet_score +   # Pattern relationships
    0.15 × distribution_score +    # Statistical balance
    0.10 × variance_norm_score     # Deviation from mean
)
```

Higher scores indicate statistically favorable numbers.

### 4. Pattern Exclusion System

Automatically rejects unrealistic combinations:

**Excluded Patterns:**
- Sequential numbers (1,2,3,4,5,6)
- Arithmetic progressions (all even, all odd, multiples)
- Single decade clustering (all 20-29)
- Extreme clustering (range < 10)
- Extreme spreading (all gaps > 8)
- Common divisors (all multiples of N)
- Palindromes and symmetrical patterns
- Excessive consecutive numbers (4+)

**Diversity Score (0-100):**
- Combination balance evaluation
- Penalties: consecutive pairs, parity imbalance, clustering
- Bonuses: wide range span, decade diversity, gap variance

Valid combinations score 60-100 (60+ = natural randomness).

### 5. Generation Strategy

**Balanced Generation:**
```python
generate_balanced_combination(
    hot_count=3,      # Hot numbers (frequent)
    cold_count=2,     # Cold numbers (rare)
    overdue_count=1   # Overdue numbers (due)
)
```

**Smart Generation:**
```python
generate_smart_combination(
    include_pairs=True,      # Use historical pairs
    include_patterns=True,   # Apply pattern analysis
    diversity_score_min=70   # Minimum diversity
)
```

**Multi-Combination:**
- Generates diverse set of N combinations
- Ensures variety across picks
- No duplicate combinations

### 6. Validation

All combinations validated against:
- No exact historical match (never played before)
- Sum within 2 standard deviations (90-168)
- Minimum odd/even ratio (at least 1 of each)
- Maximum 3 consecutive numbers
- Pattern diversity score ≥ 60
- No extreme distributions

---

## How to Use

### Web Dashboard

```powershell
.\.venv\Scripts\python app.py
```

**Endpoints:**
- `/` - Interactive dashboard with stats
- `/api/statistics` - Complete statistical analysis
- `/api/patterns` - Pattern detection results
- `/api/scores` - Individual number probability scores
- `/api/generate?count=5` - Generate N combinations
- `/api/recent-draws` - Recent draw history
- `/api/number-details/15` - Detailed analysis for number

### Python API

```python
from src.scraper import load_draws
from src.generator import CombinationGenerator

# Load historical data
draws = load_draws('data/historical_draws.csv')

# Initialize generator
generator = CombinationGenerator(draws)

# Generate balanced combination
combo = generator.generate_balanced_combination(
    hot_count=3,
    cold_count=2,
    overdue_count=1
)
print(f"Generated: {combo}")

# Generate multiple smart combinations
combos = generator.generate_multiple_smart_combinations(count=10)
for i, c in enumerate(combos, 1):
    print(f"Pick {i}: {c}")
```

### Data Updates

**Incremental Update (Recommended):**
```powershell
.\.venv\Scripts\python update_data.py
```
- Time: 10-30 seconds
- Fetches only NEW draws since last update
- Updates data/historical_draws.csv
- 99% faster than full scrape

**Full Historical Scrape (Initial Setup Only):**
```powershell
.\.venv\Scripts\python scrape_selenium.py
```
- Time: 30-60 minutes
- Fetches all draws from 1970-present
- Use only for initial setup or database rebuild

**Update Schedule:** Run after Wed/Sat draws (Thu/Sun morning)

---

## File Structure

```
LotoSwissNumbers/
├── app.py                  # Flask REST API server
├── setup.py                # Initial setup script
├── update_data.py          # Incremental data updater
├── scrape_selenium.py      # Full historical scraper
├── config.py               # Configuration & thresholds
├── requirements.txt        # Python dependencies
│
├── src/
│   ├── generator.py        # Combination generation logic
│   ├── statistics.py       # Statistical analysis
│   ├── patterns.py         # Pattern detection
│   ├── pattern_validator.py  # Exclusion rules
│   └── scraper.py          # Data loading utilities
│
├── data/
│   └── historical_draws.csv  # All historical draws (1,363 draws: 2013-2026)
│
└── templates/
    └── index.html          # Web dashboard UI
```

---

## Configuration

Edit `config.py` to adjust:

```python
ANALYSIS_CONFIG = {
    'hot_threshold_percentile': 75,    # Top 25% = hot
    'cold_threshold_percentile': 25,   # Bottom 25% = cold
    'recent_draws_count': 75,          # Recent trend window
}

PROBABILITY_WEIGHTS = {
    'frequency': 0.30,                 # Historical frequency
    'overdue': 0.20,                   # Overdue factor
    'pair_triplet': 0.25,              # Pattern matching
    'distribution': 0.15,              # Statistical balance
    'statistical_norm': 0.10           # Variance normalization
}

EXCLUSION_RULES = {
    'exclude_previous_winners': True,  # Never repeat exact draw
    'max_consecutive': 3,              # Max consecutive numbers
    'min_odd_even_ratio': 1,           # At least 1 odd and 1 even
    'stddev_multiplier': 2.0,          # Sum within 2σ
    'single_decade_max': 4             # Max per decade (10s, 20s, etc)
}
```

---

## Tech Stack

- **Python 3.12** - Core language
- **Flask 3.1** - REST API framework
- **NumPy/Pandas** - Numerical computation
- **SciPy** - Statistical functions
- **Selenium** - Web scraping (swisslos.ch)
- **BeautifulSoup** - HTML parsing
- **CSV** - Data storage

---

## Understanding the Results

**Probability Scores (0-100):**
- 80-100: Highly favorable (hot, pairs, overdue)
- 60-79: Moderately favorable
- 40-59: Neutral
- 20-39: Less favorable (cold, recent)
- 0-19: Unfavorable

**Diversity Scores (0-100):**
- 90-100: Excellent distribution (natural randomness)
- 70-89: Good distribution
- 60-69: Acceptable distribution
- <60: Unrealistic patterns (rejected)

**Number Status:**
- **Hot**: Appeared frequently in recent draws
- **Cold**: Appeared infrequently in recent draws
- **Overdue**: Due based on average appearance interval
- **Neutral**: Average behavior

**Combination Quality:**
- Sum in range [90-168] (mean ± 2σ)
- Odd/even ratio: 2:4, 3:3, or 4:2 preferred
- Includes at least one pair from historical data
- Diversity score ≥ 60
- No exact historical match

---

## Important Notes

⚠️ **Statistical Reality:**
- Each lottery draw is independent and random
- Past patterns do NOT predict future outcomes
- Statistical analysis identifies historical trends only
- No system can predict truly random events
- Use for entertainment and educational purposes

✅ **What This System Does:**
- Analyzes historical data scientifically
- Identifies statistical anomalies and patterns
- Generates balanced combinations based on probability theory
- Excludes unrealistic human-biased patterns
- Provides data-driven insights

❌ **What This System Does NOT Do:**
- Predict future winning numbers
- Guarantee lottery wins
- Overcome mathematical randomness
- Replace proper risk assessment

**Recommended Use:** Understand lottery statistics, explore probability theory, and make informed (but realistic) number selections.

---

## License

MIT License - See LICENSE file

---

**Last Updated:** February 2026 | **Python:** 3.12+ | **Data:** 1970-present
