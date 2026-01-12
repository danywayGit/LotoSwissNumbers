"""Web scraper for Swiss Lotto historical data."""

import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import time
import json
from typing import List, Dict, Optional
import re


class SwissLottoScraper:
    """Scraper for Swiss Lotto data from swisslos.ch and alternative sources."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def scrape_swisslos_results(self, year: int = None) -> List[Dict]:
        """
        Scrape results from swisslos.ch.
        Note: This is a template - actual implementation depends on website structure.
        """
        results = []
        
        # SwissLos website structure may require JavaScript rendering
        # For now, we'll provide a fallback to manual CSV import
        print("Note: SwissLos website may require JavaScript rendering.")
        print("Consider using alternative data sources or manual CSV import.")
        
        return results
    
    def scrape_lottography(self, max_draws: int = 100) -> List[Dict]:
        """
        Scrape data from lottography.com (alternative source).
        This is a backup method if official source is difficult to scrape.
        """
        results = []
        base_url = "https://www.lottography.com/ch/swiss-lotto/draw-result"
        
        try:
            response = self.session.get(base_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Parse draw results
            # Note: Actual parsing depends on current website structure
            # This is a template that needs to be updated based on HTML structure
            
            print(f"Successfully connected to lottography.com")
            print("HTML parsing needs to be implemented based on current site structure")
            
        except Exception as e:
            print(f"Error scraping lottography: {e}")
        
        return results
    
    def parse_csv_file(self, filepath: str) -> List[Dict]:
        """
        Parse Swiss Lotto results from a CSV file.
        Expected format: Date,N1,N2,N3,N4,N5,N6,Lucky,Replay,Jackpot
        Note: Replay number is optional (0-9)
        """
        results = []
        
        try:
            import csv
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        draw_data = {
                            'date': datetime.strptime(row['Date'], '%Y-%m-%d').date(),
                            'numbers': [
                                int(row['N1']),
                                int(row['N2']),
                                int(row['N3']),
                                int(row['N4']),
                                int(row['N5']),
                                int(row['N6'])
                            ],
                            'lucky_number': int(row['Lucky']),
                            'replay_number': int(row.get('Replay', 0)) if row.get('Replay') else None,
                            'jackpot': int(row.get('Jackpot', 0)) if row.get('Jackpot') else None
                        }
                        results.append(draw_data)
                    except (ValueError, KeyError) as e:
                        print(f"Error parsing row: {row}, Error: {e}")
                        continue
            
            print(f"Successfully parsed {len(results)} draws from CSV")
            
            # Sort by date in reverse order (newest first) for API consumption
            results.sort(key=lambda x: x['date'], reverse=True)
            
        except FileNotFoundError:
            print(f"CSV file not found: {filepath}")
        except Exception as e:
            print(f"Error parsing CSV: {e}")
        
        return results
    
    def generate_sample_data(self, num_draws: int = None) -> List[Dict]:
        """
        Generate sample historical data for testing purposes.
        If num_draws is None, generates all draws from 1970 to today (2 per week).
        """
        import random
        results = []
        
        start_date = datetime(1970, 1, 10).date()  # Swiss Lotto started January 10, 1970
        today = datetime.today().date()
        
        # Calculate number of draws if not specified (2 draws per week: Wed & Sat)
        if num_draws is None:
            days_diff = (today - start_date).days
            num_draws = (days_diff // 7) * 2  # 2 draws per week
            print(f"Generating all historical draws from {start_date} to {today}: {num_draws} draws")
        else:
            start_date = today - timedelta(days=num_draws * 4)
        
        # Generate draws (every Wednesday and Saturday)
        current_date = start_date
        draws_generated = 0
        
        while draws_generated < num_draws and current_date <= today:
            # Check if it's Wednesday (2) or Saturday (5)
            if current_date.weekday() in [2, 5]:
                numbers = sorted(random.sample(range(1, 43), 6))
                lucky = random.randint(1, 6)
                
                draw_data = {
                    'date': current_date,
                    'numbers': numbers,
                    'lucky_number': lucky,
                    'replay_number': random.randint(0, 9),
                    'jackpot': random.randint(1000000, 10000000)
                }
                results.append(draw_data)
                draws_generated += 1
            
            current_date += timedelta(days=1)
        
        print(f"Generated {len(results)} sample draws for testing")
        return results
    
    def fetch_latest_results(self, num_draws: int = 10) -> List[Dict]:
        """
        Fetch the most recent draw results.
        Attempts multiple sources in order of preference.
        """
        results = []
        
        # Try official source first
        print("Attempting to fetch from official sources...")
        results = self.scrape_swisslos_results()
        
        # Fallback to alternative sources
        if not results:
            print("Trying alternative sources...")
            results = self.scrape_lottography(max_draws=num_draws)
        
        # If all else fails, provide guidance for manual import
        if not results:
            print("\nAutomatic scraping not available.")
            print("Please provide historical data via:")
            print("1. CSV file using parse_csv_file()")
            print("2. Manual database entry")
            print("3. Use generate_sample_data() for testing")
        
        return results


def create_sample_csv(filepath: str = "data/sample_draws.csv", num_draws: int = None):
    """
    Create a sample CSV file with realistic draw data.
    If num_draws is None, generates all draws from 1970 to today (2 per week).
    """
    import csv
    import random
    from datetime import datetime, timedelta
    
    # Ensure directory exists
    import os
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    start_date = datetime(1970, 1, 10)  # Swiss Lotto started January 10, 1970
    today = datetime.today()
    
    # Calculate number of draws if not specified (2 draws per week: Wed & Sat)
    if num_draws is None:
        days_diff = (today - start_date).days
        num_draws = (days_diff // 7) * 2  # 2 draws per week
        print(f"Generating all historical draws from {start_date.date()} to {today.date()}: {num_draws} draws")
    
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Date', 'N1', 'N2', 'N3', 'N4', 'N5', 'N6', 'Lucky', 'Replay', 'Jackpot'])
        
        # Generate draws (every Wednesday and Saturday)
        current_date = start_date
        draws_generated = 0
        
        while draws_generated < num_draws and current_date <= today:
            # Wednesday draw
            if current_date.weekday() == 2:  # Wednesday
                numbers = sorted(random.sample(range(1, 43), 6))
                lucky = random.randint(1, 6)
                replay = random.randint(0, 9)
                jackpot = random.randint(1000000, 15000000)
                
                writer.writerow([
                    current_date.strftime('%Y-%m-%d'),
                    *numbers,
                    lucky,
                    replay,
                    jackpot
                ])
                draws_generated += 1
            
            # Saturday draw
            if current_date.weekday() == 5:  # Saturday
                numbers = sorted(random.sample(range(1, 43), 6))
                lucky = random.randint(1, 6)
                replay = random.randint(0, 9)
                jackpot = random.randint(1000000, 15000000)
                
                writer.writerow([
                    current_date.strftime('%Y-%m-%d'),
                    *numbers,
                    lucky,
                    replay,
                    jackpot
                ])
                draws_generated += 1
            
            current_date += timedelta(days=1)
    
    print(f"Sample CSV created at: {filepath} with {draws_generated} draws")


if __name__ == "__main__":
    # Test the scraper
    scraper = SwissLottoScraper()
    
    # Generate sample data for testing
    sample_data = scraper.generate_sample_data(50)
    print(f"\nSample draw: {sample_data[0]}")
    
    # Create sample CSV
    create_sample_csv()
