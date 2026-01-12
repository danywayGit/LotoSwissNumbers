"""Quick start script to initialize and run the application."""

import os
import sys
from pathlib import Path

def setup_project():
    """Initialize project directories and sample data."""
    print("=" * 60)
    print("  LotoSwissNumbers - Setup")
    print("=" * 60)
    print()
    
    # Create data directory
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    print("✓ Created data directory")
    
    # Check if sample data exists
    sample_csv = data_dir / "sample_draws.csv"
    if not sample_csv.exists():
        print("✓ Generating historical data from 2016 to today...")
        from src.scraper import create_sample_csv
        create_sample_csv(str(sample_csv))  # No num_draws = generate all from 2016 to today
        print("✓ Historical data created")
    else:
        print("✓ Sample data already exists")
        print("  To regenerate with full historical data, delete the file and run setup again")
    
    print()
    print("=" * 60)
    print("  Setup Complete!")
    print("=" * 60)
    print()
    print("To start the application, run:")
    print("  python app.py")
    print()
    print("Or run individual modules for testing:")
    print("  python src/statistics.py")
    print("  python src/patterns.py")
    print("  python src/generator.py")
    print()

if __name__ == "__main__":
    setup_project()
