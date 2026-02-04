#!/usr/bin/env python3
"""Generate 20 lottery combinations using Flask API"""

import subprocess
import time
import requests
import sys

print("\n🚀 Starting Swiss Lotto generation system...")
print("=" * 70)

# Start Flask server
proc = subprocess.Popen(
    [sys.executable, 'app.py'],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True
)

# Wait for server to start
time.sleep(5)

try:
    # Generate combinations
    response = requests.get('http://127.0.0.1:5000/api/generate', params={'count': 20})
    data = response.json()
    
    print("\n🎰 YOUR 20 SWISS LOTTO COMBINATIONS:")
    print("=" * 70)
    
    for i, combo in enumerate(data['combinations'], 1):
        nums = ', '.join(f'{n:2}' for n in sorted(combo['numbers']))
        print(f"{i:2}. Numbers: [{nums}] | Lucky: {combo['lucky']} | Replay: {combo['replay']}")
    
    print("=" * 70)
    print(f"\n✓ Generated {len(data['combinations'])} statistically-optimized combinations")
    print(f"  Based on 1,363 historical draws from 2013-2026")
    print(f"  Algorithm: Probability scoring + Pattern exclusion")
    print(f"  Good luck! 🍀\n")
    
finally:
    # Stop server
    proc.terminate()
    proc.wait()
