"""
Practical Analysis: Historical Wins + Excluded Combinations
Shows real-world filtering impact.
"""

import pandas as pd
import random
from src.pattern_validator import PatternValidator
from datetime import datetime


def ts():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def load_historical_combinations():
    """Load all historical winning combinations."""
    df = pd.read_csv('data/historical_draws.csv')
    combos = []
    for _, row in df.iterrows():
        combo = tuple(sorted([row['N1'], row['N2'], row['N3'], row['N4'], row['N5'], row['N6']]))
        combos.append(combo)
    return set(combos)


def generate_random_combination():
    """Generate a random 6-number combination."""
    return tuple(sorted(random.sample(range(1, 43), 6)))


def test_exclusion_rate(sample_size=10000):
    """Test how many random combinations get excluded."""
    validator = PatternValidator()
    historical = load_historical_combinations()
    
    excluded = 0
    historical_match = 0
    valid = 0
    
    print(f"[{ts()}] Testing {sample_size:,} random combinations...")
    
    for i in range(sample_size):
        combo = generate_random_combination()
        
        # Check if historical winner
        if combo in historical:
            historical_match += 1
            continue
        
        # Check if excluded by our rules
        is_valid, _ = validator.is_valid_combination(list(combo))
        
        if is_valid:
            valid += 1
        else:
            excluded += 1
    
    return {
        'total': sample_size,
        'historical': historical_match,
        'excluded': excluded,
        'valid': valid
    }


def main():
    print(f"\n[{ts()}] Starting practical analysis...")
    print("=" * 90)
    print(" PRACTICAL ANALYSIS: Real-World Filtering Impact")
    print("=" * 90)
    
    # Load historical data
    print(f"\n[{ts()}] Loading historical data...")
    historical = load_historical_combinations()
    total_combos = 5_245_786
    
    print(f"[{ts()}] Done!\n")
    print(f"{'═'*90}")
    print(" HISTORICAL WINS")
    print(f"{'═'*90}")
    print(f"\n  Total possible combinations: {total_combos:,}")
    print(f"  Historical wins (already used): {len(historical):,}")
    print(f"  Percentage used: {len(historical)/total_combos*100:.6f}%")
    print(f"  Remaining unused: {total_combos - len(historical):,}")
    print(f"  Chance of picking unused: {(total_combos - len(historical))/total_combos*100:.4f}%")
    
    # Test exclusion rules
    print(f"\n{'═'*90}")
    print(" PATTERN EXCLUSION RULES")
    print(f"{'═'*90}")
    print("\n  Testing with 10,000 random combinations...")
    
    results = test_exclusion_rate(10000)
    
    print(f"\n[{ts()}] Results:")
    print(f"\n  Generated: {results['total']:,}")
    print(f"  Already won historically: {results['historical']:,} ({results['historical']/results['total']*100:.2f}%)")
    print(f"  Excluded by rules: {results['excluded']:,} ({results['excluded']/results['total']*100:.2f}%)")
    print(f"  Valid & new: {results['valid']:,} ({results['valid']/results['total']*100:.2f}%)")
    
    # Estimate total exclusions
    excluded_pct = results['excluded'] / results['total']
    estimated_excluded = int(total_combos * excluded_pct)
    
    print(f"\n{'═'*90}")
    print(" ESTIMATED FILTERING")
    print(f"{'═'*90}")
    print(f"\n  Total combinations: {total_combos:,}")
    print(f"  Historical wins: {len(historical):,} ({len(historical)/total_combos*100:.4f}%)")
    print(f"  Estimated excluded by rules: ~{estimated_excluded:,} ({excluded_pct*100:.2f}%)")
    print(f"  Remaining valid pool: ~{total_combos - len(historical) - estimated_excluded:,}")
    
    effective_pool = total_combos - len(historical) - estimated_excluded
    print(f"\n{'═'*90}")
    print(" YOUR ACTUAL ODDS")
    print(f"{'═'*90}")
    print(f"\n  📊 MATHEMATICAL (no filtering):")
    print(f"     Pool: {total_combos:,} combinations")
    print(f"     Odds: 1 in {total_combos:,}")
    print(f"     Probability: {1/total_combos*100:.8f}%")
    
    print(f"\n  🎯 PRACTICAL (with our system):")
    print(f"     Pool: ~{effective_pool:,} combinations")
    print(f"     Odds: 1 in {effective_pool:,}")
    print(f"     Probability: {1/effective_pool*100:.8f}%")
    
    improvement = (1/effective_pool - 1/total_combos) / (1/total_combos) * 100
    print(f"\n     Improvement: {improvement:.6f}%")
    
    print(f"\n{'─'*90}")
    print(" IMPORTANT NOTES")
    print(f"{'─'*90}")
    print("\n  ⚠️  This is NOT real improvement because:")
    print("     • We don't know which combinations will win")
    print("     • Excluded combos are just as likely to win as valid ones")
    print("     • We're reducing our choices, not increasing win probability")
    print("     • Historical wins are <0.03% of total - negligible impact")
    
    print(f"\n  ✅ What we ACTUALLY do:")
    print("     • Generate natural-looking combinations")
    print("     • Avoid obvious human patterns")
    print("     • Create balanced, diverse picks")
    print("     • Reduce psychological regret (no '1,2,3,4,5,6' losses)")
    
    print(f"\n{'═'*90}")
    print(" FINAL ANSWER")
    print(f"{'═'*90}")
    print(f"\n  Chance to pick a combination that hasn't won yet:")
    print(f"     {(total_combos - len(historical))/total_combos*100:.4f}%")
    print(f"     (basically 100% - only {len(historical):,} of {total_combos:,} have won)")
    
    print(f"\n  Combinations excluded by our rules:")
    print(f"     ~{excluded_pct*100:.1f}% of all possible combinations")
    
    print(f"\n  Does this improve your odds?")
    print(f"     ❌ NO - Same random chance")
    print(f"     ✅ YES - Better quality picks (psychological benefit)")
    
    print(f"\n[{ts()}] Analysis complete!")
    print("=" * 90 + "\n")


if __name__ == "__main__":
    main()
