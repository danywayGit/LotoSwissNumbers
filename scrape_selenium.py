"""
Swiss Lotto Selenium Scraper
Automated browser scraping to fetch ALL historical draws from swisslos.ch
Uses Selenium to navigate the JavaScript-rendered website.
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

class SwissLottoSeleniumScraper:
    """Scrape Swiss Lotto using Selenium."""
    
    def __init__(self, headless=True):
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
        
        self.draws = []
        print("✓ Browser initialized")
    
    def parse_current_draw(self):
        """Parse the currently displayed draw."""
        try:
            # Get page source and parse with BeautifulSoup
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
            
            # Extract date - try multiple methods (most reliable first)
            import re
            
            # Method 1: Hidden input field (most reliable)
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
                    # Format: "Sat, 10.01.2026"
                    date_match = re.search(r'(\d{2}\.\d{2}\.\d{4})', date_text)
                    if date_match:
                        try:
                            draw['date'] = datetime.strptime(date_match.group(1), '%d.%m.%Y').date()
                        except:
                            pass
            
            # Method 3: Try other selectors as fallback
            if not draw['date']:
                date_selectors = [
                    ('p', 'actual-numbers__date'),
                    ('div', 'actual-numbers__header'),
                ]
                
                for tag, class_name in date_selectors:
                    date_elem = soup.find(tag, class_=class_name)
                    if date_elem:
                        date_text = date_elem.get_text(strip=True)
                        date_patterns = [
                            (r'(\d{2}\.\d{2}\.\d{4})', '%d.%m.%Y'),
                            (r'(\d{1,2}/\d{1,2}/\d{4})', '%d/%m/%Y'),
                            (r'(\d{4}-\d{2}-\d{2})', '%Y-%m-%d'),
                        ]
                        
                        for pattern, date_format in date_patterns:
                            date_match = re.search(pattern, date_text)
                            if date_match:
                                try:
                                    draw['date'] = datetime.strptime(date_match.group(1), date_format).date()
                                    break
                                except:
                                    continue
                        
                        if draw['date']:
                            break
            
            # Extract jackpot
            jackpot_elem = soup.find('div', attrs={'data-jackpot': True})
            if jackpot_elem:
                jackpot_str = jackpot_elem.get('data-jackpot', '0')
                try:
                    draw['jackpot'] = int(jackpot_str)
                except:
                    pass
            
            # Validate draw
            if draw['numbers'] and len(draw['numbers']) == 6:
                return draw
                
        except Exception as e:
            print(f"Error parsing draw: {e}")
        
        return None
    
    def click_calendar_and_select_date(self, target_date):
        """Click calendar button and select a specific date."""
        try:
            # Find the calendar button
            calendar_button = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.CLASS_NAME, "js-datepicker-trigger"))
            )
            
            calendar_button.click()
            time.sleep(2)
            
            # Try to find the date input field
            date_input_selectors = [
                "//input[@type='date']",
                "//input[contains(@class, 'datepicker')]",
                "//input[@name='date']"
            ]
            
            date_input = None
            for selector in date_input_selectors:
                try:
                    date_input = self.driver.find_element(By.XPATH, selector)
                    if date_input:
                        break
                except:
                    continue
            
            if date_input:
                # Try to set value using JavaScript (bypasses readonly/disabled)
                date_str = target_date.strftime('%Y-%m-%d')
                try:
                    self.driver.execute_script(
                        "arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change'));",
                        date_input, date_str
                    )
                    time.sleep(1)
                    
                    # Try to submit or trigger change
                    try:
                        date_input.send_keys('\n')
                    except:
                        pass
                    
                    time.sleep(3)
                    print(f"  ✓ Set date via JavaScript: {date_str}")
                    return True
                except Exception as e:
                    print(f"  ✗ JavaScript set failed: {e}")
            
            # Alternative: Try to find and click date cells in calendar popup
            # Look for the specific date in the calendar
            day_str = str(target_date.day)
            month_year = target_date.strftime('%B %Y')  # e.g., "January 2025"
            
            try:
                # Find all date cells
                date_cells = self.driver.find_elements(By.XPATH, 
                    f"//td[contains(@class, 'day') and text()='{day_str}']")
                
                if date_cells:
                    for cell in date_cells:
                        if cell.is_displayed():
                            cell.click()
                            time.sleep(3)
                            print(f"  ✓ Clicked date cell: {target_date.strftime('%Y-%m-%d')}")
                            return True
            except Exception as e:
                print(f"  ✗ Click date cell failed: {e}")
            
            return False
            
        except Exception as e:
            print(f"  ✗ Calendar error: {e}")
            return False
    
    def scrape_by_date_range(self, start_date, end_date):
        """Scrape draws by iterating through dates using calendar picker."""
        from datetime import timedelta
        
        print(f"\nUsing calendar date picker to fetch historical data")
        print(f"Date range: {start_date} to {end_date}")
        
        current_date = end_date
        dates_without_draws = 0
        
        while current_date >= start_date and len(self.draws) < 10000:
            # Try to select this date using calendar
            if self.click_calendar_and_select_date(current_date):
                time.sleep(2)
                
                # Parse draw for this date
                draw = self.parse_current_draw()
                
                if draw:
                    # Check if not duplicate
                    is_duplicate = any(
                        d.get('numbers') == draw.get('numbers') and 
                        d.get('lucky_number') == draw.get('lucky_number')
                        for d in self.draws
                    )
                    
                    if not is_duplicate:
                        self.draws.append(draw)
                        dates_without_draws = 0
                        
                        if len(self.draws) % 50 == 0:
                            print(f"✓ Progress: {len(self.draws)} draws ({current_date})")
                        elif len(self.draws) % 10 == 0:
                            print(f"  ... {len(self.draws)} draws")
                else:
                    dates_without_draws += 1
            
            # Move to previous draw date (typically Wed/Sat - 3-4 days)
            current_date -= timedelta(days=3)
            
            # If too many dates without draws, we might be before lottery started
            if dates_without_draws > 30:
                print(f"\n✓ No draws found for 30+ consecutive dates - reached start of lottery")
                break
        
        return len(self.draws)
    
    def click_load_more(self):
        """Try to click 'Load More' or 'Previous draw' button."""
        try:
            # Try different button selectors - prioritize "Previous draw"
            selectors = [
                "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'previous draw')]",
                "//a[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'previous draw')]",
                "//button[contains(text(), 'Previous')]",
                "//a[contains(text(), 'Previous')]",
                "//button[contains(text(), 'Load')]",
                "//button[contains(text(), 'More')]",
                "//a[contains(text(), 'Older')]",
                "//button[@class*='load-more']",
                "//button[@class*='previous']",
            ]
            
            for selector in selectors:
                try:
                    button = WebDriverWait(self.driver, 3).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    button.click()
                    time.sleep(0.3)  # Minimal wait for content to load
                    return True
                except:
                    continue
            
            return False
            
        except Exception as e:
            return False
    
    def scroll_page(self):
        """Scroll down to trigger lazy loading."""
        try:
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1)
            return True
        except:
            return False
    
    def scrape_all_draws(self, max_draws=10000, use_calendar=False):
        """Scrape all available draws from the winning numbers page."""
        from datetime import datetime, timedelta
        
        print("\n" + "="*80)
        print("SELENIUM SCRAPER - Fetching Swiss Lotto Draws")
        print("="*80)
        print(f"Target: Up to {max_draws} draws")
        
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
            
            # Parse initial draw
            draw = self.parse_current_draw()
            if draw:
                self.draws.append(draw)
                print(f"\n✓ Draw 1: {draw['date']} - {draw['numbers']}")
            
            # Use button clicking method (reliable)
            print("\n" + "="*80)
            print("METHOD: Clicking 'Previous Draw' Button (OPTIMIZED)")
            print("="*80)
            print(f"Estimated time: ~{max_draws * 0.5 / 60:.0f} minutes (0.5s per draw)")
            print(f"Started at: {datetime.now().strftime('%H:%M:%S')}")
            print("Progress every 10 draws | Auto-save every 10\n")
            
            consecutive_failures = 0
            clicks_without_new_data = 0
            
            while len(self.draws) < max_draws:
                # Try clicking load more button
                clicked = self.click_load_more()
                
                if not clicked:
                    consecutive_failures += 1
                    if consecutive_failures >= 5:
                        print(f"\n✓ 'Previous draw' button no longer available")
                        break
                    time.sleep(0.3)
                    continue
                
                consecutive_failures = 0
                
                # Parse new draw
                current_count = len(self.draws)
                draw = self.parse_current_draw()
                
                if draw:
                    # Check if this is a duplicate
                    is_duplicate = any(
                        d.get('numbers') == draw.get('numbers') and 
                        d.get('lucky_number') == draw.get('lucky_number')
                        for d in self.draws
                    )
                    
                    if not is_duplicate:
                        self.draws.append(draw)
                        clicks_without_new_data = 0
                        
                        # Progress update and auto-save every 10 draws
                        if len(self.draws) % 10 == 0:
                            print(f"  ⚡ {len(self.draws)} draws @ {datetime.now().strftime('%H:%M:%S')}")
                            self.save_to_csv()
                            print(f"  💾 Saved")
                    else:
                        clicks_without_new_data += 1
                        if clicks_without_new_data >= 20:
                            print(f"\n✓ Reached end (20 duplicates in a row)")
                            break
                else:
                    clicks_without_new_data += 1
                    if clicks_without_new_data >= 20:
                        print(f"\n✓ No more draws found after {clicks_without_new_data} attempts")
                        break
                
                # No extra delay - button click already has minimal wait
            
            return self.draws
            
        except Exception as e:
            print(f"\n✗ Error during scraping: {e}")
            return self.draws
    
    def save_to_csv(self, filepath='data/selenium_draws.csv'):
        """Save scraped draws to CSV."""
        if not self.draws:
            print("No draws to save")
            return
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Date', 'N1', 'N2', 'N3', 'N4', 'N5', 'N6', 'Lucky', 'Replay', 'Jackpot'])
            
            for draw in self.draws:
                if draw['numbers'] and len(draw['numbers']) == 6:
                    writer.writerow([
                        draw['date'] if draw['date'] else '',
                        *sorted(draw['numbers']),
                        draw['lucky_number'] or 0,
                        draw['replay_number'] or 0,
                        draw['jackpot'] or 0
                    ])
        
        print(f"\n✓ Saved {len(self.draws)} draws to {filepath}")


def main():
    import sys
    
    print("\n" + "🎰" * 40)
    print("SWISS LOTTO SELENIUM SCRAPER")
    print("🎰" * 40)
    
    headless = True
    if len(sys.argv) > 1 and sys.argv[1] == '--visible':
        headless = False
        print("\nRunning in VISIBLE mode (you'll see the browser)")
    else:
        print("\nRunning in HEADLESS mode (browser runs in background)")
        print("Use --visible flag to see the browser window")
    
    try:
        scraper = SwissLottoSeleniumScraper(headless=headless)
        draws = scraper.scrape_all_draws()
        
        if draws:
            scraper.save_to_csv('data/selenium_draws.csv')
            
            print("\n" + "="*80)
            print("IMPORTANT NOTE")
            print("="*80)
            print("The swisslos.ch website only shows the LATEST draw on the page.")
            print("There's no 'Load More' button or pagination visible.")
            print("\nThis means we can only get the most recent draw via Selenium.")
            print("\nTo get ALL historical data, we need:")
            print("  1. Find a hidden pagination URL pattern")
            print("  2. Or access a different page with archives")
            print("  3. Or use manual data entry/API combination")
            print("="*80)
        else:
            print("\n✗ No draws found")
    
    except KeyboardInterrupt:
        print("\n\nScraping cancelled by user")
    except Exception as e:
        print(f"\n✗ Error: {e}")


if __name__ == "__main__":
    main()
