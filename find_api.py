"""
Try to find API endpoints or data sources for Swiss Lotto historical data
"""
import requests
from datetime import datetime, timedelta

def test_api_endpoints():
    """Test various potential API endpoints."""
    
    base_urls = [
        "https://www.swisslos.ch/api/draws/swisslotto",
        "https://api.swisslos.ch/draws/swisslotto",
        "https://www.swisslos.ch/data/swisslotto",
        "https://www.swisslos.ch/en/swisslotto/data/results",
    ]
    
    headers = {
        'User-Agent': 'Mozilla/5.0',
        'Accept': 'application/json'
    }
    
    print("Testing potential API endpoints...\n")
    
    for base_url in base_urls:
        variants = [
            base_url,
            f"{base_url}/all",
            f"{base_url}/history",
            f"{base_url}?limit=1000",
            f"{base_url}/2025",
            f"{base_url}.json",
        ]
        
        for url in variants:
            try:
                response = requests.get(url, headers=headers, timeout=5)
                if response.status_code == 200:
                    print(f"✓ FOUND: {url}")
                    print(f"  Content-Type: {response.headers.get('Content-Type')}")
                    print(f"  Size: {len(response.content)} bytes")
                    if len(response.content) < 1000:
                        print(f"  Content: {response.text[:500]}")
                    print()
            except:
                pass

if __name__ == '__main__':
    test_api_endpoints()
