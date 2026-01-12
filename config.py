"""Configuration settings for LotoSwissNumbers application."""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Database
DATABASE_PATH = BASE_DIR / "data" / "lotto.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# Swiss Lotto Configuration
LOTTO_CONFIG = {
    "main_numbers": {
        "count": 6,
        "min": 1,
        "max": 42
    },
    "lucky_number": {
        "count": 1,
        "min": 1,
        "max": 6
    },
    "high_low_threshold": 21,  # Numbers 1-21 are LOW, 22-42 are HIGH
    "draws_per_week": 2  # Wednesday & Saturday
}

# Data Sources
SWISSLOS_URLS = {
    "results": "https://www.swisslos.ch/en/swisslotto/information/winning-numbers/winning-numbers.html",
    "statistics": "https://www.swisslos.ch/en/swisslotto/information/statistics/frequency-of-drawing.html"
}

# Analysis Settings
ANALYSIS_CONFIG = {
    "hot_threshold_percentile": 75,  # Top 25% are hot numbers
    "cold_threshold_percentile": 25,  # Bottom 25% are cold numbers
    "recent_draws_count": 75,  # Analyze last 75 draws for trends
    "short_term_draws": 20,  # Short-term trend analysis
    "min_historical_draws": 500  # Minimum draws needed for reliable analysis
}

# Probability Weights
PROBABILITY_WEIGHTS = {
    "frequency": 0.30,
    "overdue": 0.20,
    "pair_triplet": 0.25,
    "distribution": 0.15,
    "statistical_norm": 0.10
}

# Exclusion Rules
EXCLUSION_RULES = {
    "exclude_previous_winners": True,
    "max_consecutive": 3,  # Max consecutive numbers allowed
    "min_odd_even_ratio": 1,  # At least 1 odd and 1 even
    "stddev_multiplier": 2.0,  # Exclude sums beyond 2 std deviations
    "single_decade_max": 4  # Max numbers from same decade
}

# Optimal Distribution Patterns (based on historical data)
OPTIMAL_PATTERNS = {
    "odd_even": {
        "2:4": 0.35,  # 35% of draws
        "3:3": 0.30,  # 30% of draws
        "4:2": 0.25   # 25% of draws
    },
    "high_low": {
        "3:3": 0.36,  # 36% of draws
        "4:2": 0.26,  # 26% of draws
        "2:4": 0.24   # 24% of draws
    }
}

# Web Dashboard
FLASK_CONFIG = {
    "host": "127.0.0.1",
    "port": 5000,
    "debug": True
}

# Visualization
VIZ_CONFIG = {
    "figure_size": (12, 6),
    "color_palette": "viridis",
    "hot_color": "#FF4444",
    "cold_color": "#4444FF",
    "neutral_color": "#AAAAAA"
}
