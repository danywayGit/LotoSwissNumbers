"""
Fast scraper for Swiss Lotto historical data from lotteryguru.com
"""

import requests
from bs4 import BeautifulSoup
import csv
import time
from datetime import datetime
import re
import os


class LotteryGuruScraper:
    def __init__(self):
        self.base_url = "https://lotteryguru.com/switzerland-lottery-results/ch-swiss-lotto/ch-swiss-lotto-results-history"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.draws = []
    
    def parse_page(self, html):
        """Parse a single page of results."""
        soup = BeautifulSoup(html, 'html.parser')
        page_draws = []
        
        # Find all draw containers (class contains lg-line)
        draws_container = soup.find_all('div', class_=lambda x: x and 'lg-line' in x)
        
        for draw_elem in draws_container:
            draw = {
                'date': None,
                'numbers': [],
                'lucky_number': None,
                'replay_number': None,
                'jackpot': None
            }
            
            # Extract date
            date_divs = draw_elem.find_all('div', class_=lambda x: x and 'lg-date' in x)
            if len(date_divs) >= 2:
                # Second div has the date - need to get all text including year outside <strong>
                date_div = date_divs[1]
                # Get text with separator to ensure space between strong and following text
                date_text = ' '.join(date_div.stripped_strings)
                # Format: "10 Jan 2026"
                try:
                    date_text = re.sub(r'\s+', ' ', date_text)  # Normalize spaces
                    draw['date'] = datetime.strptime(date_text, '%d %b %Y').date()
                except Exception as e:
                    pass
            
            # Extract numbers
            numbers_list = draw_elem.find('ul', class_='lg-numbers-small')
            if numbers_list:
                number_items = numbers_list.find_all('li', class_='lg-number')
                
                for item in number_items:
                    try:
                        number = int(item.get_text(strip=True))
                        
                        # Check if it's the lucky number (has lg-reversed class)
                        if 'lg-reversed' in item.get('class', []):
                            draw['lucky_number'] = number
                        else:
                            draw['numbers'].append(number)
                    except ValueError:
                        continue
            
            # Extract replay number
            replay_div = draw_elem.find('div', class_='lg-draw-additional')
            if replay_div:
                replay_span = replay_div.find('span')
                if replay_span:
                    try:
                        draw['replay_number'] = int(replay_span.get_text(strip=True))
                    except:
                        pass
            
            # Extract jackpot
            jackpot_div = draw_elem.find('div', class_='lg-jackpot')
            if jackpot_div:
                jackpot_text = jackpot_div.get_text(strip=True)
                # Format: "2,700,000CHF"
                jackpot_clean = re.sub(r'[^\d]', '', jackpot_text)
                try:
                    draw['jackpot'] = int(jackpot_clean)
                except:
                    pass
            
            # Validate and add draw
            if draw['numbers'] and len(draw['numbers']) == 6 and draw['date']:
                page_draws.append(draw)
        
        return page_draws
    
    def find_next_page_url(self, html, current_page):
        """Find the URL for the next page using ?page=N pattern."""
        soup = BeautifulSoup(html, 'html.parser')
        
        # Check if "Next Page" link exists (indicates more pages available)
        next_link = soup.find('a', class_='pagination-next')
        
        if next_link:
            # Build next page URL with ?page=N
            next_page = current_page + 1
            return f"{self.base_url}?page={next_page}"
        
        return None
    
    def scrape_all_pages(self, max_pages=500):
        """Scrape all pages of results."""
        print("="*80)
        print("LOTTERYGURU.COM SCRAPER - Fast Swiss Lotto Data Fetching")
        print("="*80)
        print(f"Target: Up to {max_pages} pages of results")
        
        current_url = self.base_url
        page_num = 1
        
        while page_num <= max_pages and current_url:
            print(f"\nPage {page_num}: Fetching...")
            
            try:
                response = self.session.get(current_url, timeout=15)
                
                if response.status_code != 200:
                    print(f"  ✗ Error: Status {response.status_code}")
                    break
                
                # Parse this page
                page_draws = self.parse_page(response.text)
                
                if page_draws:
                    self.draws.extend(page_draws)
                    print(f"  ✓ Found {len(page_draws)} draws (Total: {len(self.draws)})")
                    
                    # Show date range for this page
                    if page_draws[0]['date'] and page_draws[-1]['date']:
                        print(f"  Range: {page_draws[-1]['date']} to {page_draws[0]['date']}")
                else:
                    print(f"  ⚠ No draws found on this page - stopping scrape")
                    break
                
                # Find next page
                next_url = self.find_next_page_url(response.text, page_num)
                
                if not next_url:
                    print(f"\n✓ No more pages found - scraping complete!")
                    break
                
                current_url = next_url
                page_num += 1
                
                # Be nice to the server
                time.sleep(0.5)
                
                # Save checkpoint every 50 pages
                if page_num % 50 == 0:
                    self.save_to_csv(f'data/lotteryguru_checkpoint_page{page_num}.csv')
                    print(f"  💾 Checkpoint saved")
                
            except Exception as e:
                print(f"  ✗ Error: {e}")
                break
        
        print(f"\n" + "="*80)
        print(f"SCRAPING COMPLETED!")
        print(f"="*80)
        print(f"Total pages: {page_num}")
        print(f"Total draws: {len(self.draws)}")
        
        if self.draws:
            dates = [d['date'] for d in self.draws if d.get('date')]
            if dates:
                print(f"Date range: {min(dates)} to {max(dates)}")
        
        return self.draws
    
    def save_to_csv(self, filepath='data/real_draws.csv'):
        """Save draws to CSV."""
        if not self.draws:
            print("No draws to save")
            return
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Date', 'N1', 'N2', 'N3', 'N4', 'N5', 'N6', 'Lucky', 'Replay', 'Jackpot'])
            
            for draw in self.draws:
                # Sort numbers
                numbers = sorted(draw['numbers'])
                
                row = [
                    draw['date'],
                    *numbers,
                    draw.get('lucky_number', ''),
                    draw.get('replay_number', ''),
                    draw.get('jackpot', '')
                ]
                writer.writerow(row)
        
        print(f"\n✓ Saved {len(self.draws)} draws to {filepath}")


def main():
    import sys
    
    max_pages = 500
    if len(sys.argv) > 1:
        try:
            max_pages = int(sys.argv[1])
        except:
            pass
    
    print("\n🚀 FAST SWISS LOTTO SCRAPER")
    print("Using lotteryguru.com (much faster than swisslos.ch!)\n")
    
    scraper = LotteryGuruScraper()
    scraper.scrape_all_pages(max_pages=max_pages)
    scraper.save_to_csv('data/real_draws.csv')
    
    print("\n" + "="*80)
    print("SUCCESS!")
    print("="*80)
    print(f"✓ Saved {len(scraper.draws)} draws to data/real_draws.csv")
    print("\nNext steps:")
    print("1. Verify the data: Get-Content data\\real_draws.csv | Select-Object -First 10")
    print("2. Replace sample data: Move-Item data\\real_draws.csv data\\sample_draws.csv -Force")
    print("3. Run the app: .\\venv\\Scripts\\python app.py")
    print("="*80)


if __name__ == '__main__':
    main()
