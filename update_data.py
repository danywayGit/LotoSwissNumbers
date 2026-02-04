"""
Incremental Swiss Lotto Data Updater
Only fetches NEW draws since the last recorded draw in the CSV file.
Much faster than re-scraping all historical data.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import csv
import time
from datetime import datetime
import os

class IncrementalUpdater:
    """Update Swiss Lotto data incrementally."""
    
    def __init__(self, csv_filepath='data/historical_draws.csv', headless=True):
        """
        Initialize incremental updater.
        
        Args:
            csv_filepath: Path to CSV file to update (default: data/historical_draws.csv)
            headless: Run browser in headless mode (default: True)
        """
        self.csv_filepath = csv_filepath
        self.new_draws = []
        self.latest_existing_date = None
        
        print("Initializing browser...")
        chrome_options = Options()
        if headless:
            chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        self.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=chrome_options
        )
        print("✓ Browser initialized")
    
    def get_latest_date_from_csv(self):
        """Read the latest draw date from existing CSV file."""
        if not os.path.exists(self.csv_filepath):
            print(f"✗ CSV file not found: {self.csv_filepath}")
            return None
        
        try:
            with open(self.csv_filepath, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader)  # Skip header
                first_row = next(reader)  # First data row (newest draw)
                date_str = first_row[0]
                
                # Parse date (format: YYYY-MM-DD)
                latest_date = datetime.strptime(date_str, '%Y-%m-%d').date()
                print(f"✓ Latest existing draw: {latest_date}")
                return latest_date
                
        except Exception as e:
            print(f"✗ Error reading CSV: {e}")
            return None
    
    def parse_current_draw(self):
        """Parse the currently displayed draw."""
        try:
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            draw = {
                'date': None,
                'numbers': [],
                'lucky_number': None,
                'replay_number': None,
                'jackpot': None
            }
            
            # Extract numbers
            numbers_section = soup.find('ul', class_='actual-numbers__numbers')
            if numbers_section:
                number_elements = numbers_section.find_all('li', class_='actual-numbers__number')
                
                for elem in number_elements:
                    number_text = elem.get_text(strip=True)
                    try:
                        number = int(number_text)
                        classes = ' '.join(elem.get('class', []))
                        
                        if 'lucky' in classes:
                            draw['lucky_number'] = number
                        elif 'replay' in classes:
                            draw['replay_number'] = number
                        elif 'normal' in classes:
                            draw['numbers'].append(number)
                    except ValueError:
                        continue
            
            # Extract date
            import re
            
            # Method 1: Hidden input field
            date_input = soup.find('input', {'id': 'currentDate'})
            if date_input and date_input.get('value'):
                try:
                    draw['date'] = datetime.strptime(date_input['value'], '%d.%m.%Y').date()
                except:
                    pass
            
            # Method 2: Date-time span
            if not draw['date']:
                date_span = soup.find('span', class_='actual-numbers__date-time')
                if date_span:
                    date_text = date_span.get_text(strip=True)
                    date_match = re.search(r'(\d{2}\.\d{2}\.\d{4})', date_text)
                    if date_match:
                        try:
                            draw['date'] = datetime.strptime(date_match.group(1), '%d.%m.%Y').date()
                        except:
                            pass
            
            # Extract jackpot
            jackpot_elem = soup.find('div', attrs={'data-jackpot': True})
            if jackpot_elem:
                jackpot_str = jackpot_elem.get('data-jackpot', '0')
                try:
                    draw['jackpot'] = int(jackpot_str)
                except:
                    pass
            
            # Validate draw
            if draw['numbers'] and len(draw['numbers']) == 6 and draw['date']:
                return draw
                
        except Exception as e:
            print(f"✗ Error parsing draw: {e}")
        
        return None
    
    def click_previous_button(self):
        """Click the 'Previous draw' button."""
        try:
            selectors = [
                "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'previous draw')]",
                "//a[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'previous draw')]",
                "//button[contains(text(), 'Previous')]",
                "//a[contains(text(), 'Previous')]",
            ]
            
            for selector in selectors:
                try:
                    button = WebDriverWait(self.driver, 3).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    button.click()
                    time.sleep(0.5)
                    return True
                except:
                    continue
            
            return False
            
        except Exception as e:
            return False
    
    def fetch_new_draws(self):
        """Fetch only NEW draws that are not in the CSV yet."""
        print("\n" + "="*80)
        print("INCREMENTAL UPDATE - Fetching New Draws Only")
        print("="*80)
        
        # Get latest existing date
        self.latest_existing_date = self.get_latest_date_from_csv()
        if not self.latest_existing_date:
            print("\n✗ Could not determine latest date. Run full scrape instead.")
            return []
        
        url = "https://www.swisslos.ch/en/swisslotto/information/winning-numbers/winning-numbers.html"
        print(f"\nLoading: {url}")
        
        try:
            self.driver.get(url)
            print("✓ Page loaded")
            
            # Wait for numbers to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "actual-numbers__numbers"))
            )
            print("✓ Draw data loaded")
            
            print(f"\nFetching draws newer than: {self.latest_existing_date}")
            print("="*80)
            
            consecutive_failures = 0
            reached_existing_data = False
            
            while True:
                # Parse current draw
                draw = self.parse_current_draw()
                
                if draw:
                    # Check if this draw is newer than our latest existing draw
                    if draw['date'] > self.latest_existing_date:
                        # This is a NEW draw - add it
                        is_duplicate = any(
                            d.get('numbers') == draw.get('numbers') and 
                            d.get('lucky_number') == draw.get('lucky_number')
                            for d in self.new_draws
                        )
                        
                        if not is_duplicate:
                            self.new_draws.append(draw)
                            print(f"  ✓ NEW: {draw['date']} - {sorted(draw['numbers'])} + L{draw['lucky_number']}")
                        
                        # Click previous to continue checking
                        if not self.click_previous_button():
                            consecutive_failures += 1
                            if consecutive_failures >= 3:
                                print("\n✓ No more 'Previous' button")
                                break
                        else:
                            consecutive_failures = 0
                    
                    elif draw['date'] == self.latest_existing_date:
                        # Reached existing data
                        print(f"\n✓ Reached existing data: {draw['date']}")
                        reached_existing_data = True
                        break
                    
                    else:
                        # This draw is OLDER than our latest - we're done
                        print(f"\n✓ Found older draw ({draw['date']}) - stopping")
                        reached_existing_data = True
                        break
                
                else:
                    # Failed to parse - try previous
                    if not self.click_previous_button():
                        consecutive_failures += 1
                        if consecutive_failures >= 3:
                            print("\n✓ No more draws available")
                            break
                    else:
                        consecutive_failures = 0
            
            print("\n" + "="*80)
            print(f"✓ Found {len(self.new_draws)} new draw(s)")
            print("="*80)
            
            return self.new_draws
            
        except Exception as e:
            print(f"\n✗ Error during update: {e}")
            return self.new_draws
    
    def append_new_draws_to_csv(self):
        """Append new draws to the beginning of the CSV file."""
        if not self.new_draws:
            print("\nℹ No new draws to add")
            return
        
        try:
            # Read existing data
            existing_rows = []
            with open(self.csv_filepath, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                header = next(reader)
                existing_rows = list(reader)
            
            # Sort new draws by date (newest first)
            self.new_draws.sort(key=lambda x: x['date'], reverse=True)
            
            # Prepare new rows
            new_rows = []
            for draw in self.new_draws:
                if draw['numbers'] and len(draw['numbers']) == 6:
                    new_rows.append([
                        draw['date'],
                        *sorted(draw['numbers']),
                        draw['lucky_number'] or 0,
                        draw['replay_number'] or 0,
                        draw['jackpot'] or 0
                    ])
            
            # Write combined data (new rows first, then existing)
            with open(self.csv_filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(header)
                writer.writerows(new_rows)
                writer.writerows(existing_rows)
            
            print(f"\n✓ Added {len(new_rows)} new draw(s) to {self.csv_filepath}")
            print("="*80)
            
            # Show new draws
            print("\nNEW DRAWS ADDED:")
            for draw in self.new_draws:
                print(f"  {draw['date']} | {sorted(draw['numbers'])} | Lucky: {draw['lucky_number']} | Replay: {draw['replay_number']}")
            
        except Exception as e:
            print(f"\n✗ Error updating CSV: {e}")
    
    def close(self):
        """Close the browser."""
        if self.driver:
            self.driver.quit()
            print("\n✓ Browser closed")


def main():
    import sys
    
    print("\n" + "🔄" * 40)
    print("SWISS LOTTO INCREMENTAL UPDATER")
    print("🔄" * 40)
    print("\nThis script only fetches NEW draws since your last update.")
    print("Much faster than re-scraping all historical data!")
    
    # Parse arguments
    headless = True
    csv_file = 'data/historical_draws.csv'
    
    if '--visible' in sys.argv:
        headless = False
        print("\nRunning in VISIBLE mode")
    else:
        print("\nRunning in HEADLESS mode (use --visible to see browser)")
    
    print(f"Target file: {csv_file}")
    
    updater = None
    try:
        updater = IncrementalUpdater(csv_filepath=csv_file, headless=headless)
        new_draws = updater.fetch_new_draws()
        
        if new_draws:
            updater.append_new_draws_to_csv()
            print(f"\n🎉 SUCCESS! Added {len(new_draws)} new draw(s)")
        else:
            print("\n✓ No new draws found - data is up to date!")
    
    except KeyboardInterrupt:
        print("\n\nUpdate cancelled by user")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if updater:
            updater.close()


if __name__ == "__main__":
    main()
