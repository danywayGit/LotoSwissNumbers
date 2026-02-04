"""
Probability Analysis: Statistical System vs Random Selection
Pure mathematical analysis (instant).
"""

import math
from datetime import datetime


def ts():
    """Return timestamp."""
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def main():
    print(f"\n[{ts()}] Starting analysis...")
    print("=" * 90)
    print(" PROBABILITY ANALYSIS: Statistical System vs Random Selection")
    print("=" * 90)
    
    # Pure math calculation
    print(f"\n[{ts()}] Calculating...")
    total_combos = math.comb(42, 6)
    probability = 1 / total_combos
    
    print(f"[{ts()}] Done!\n")
    print(f"{'═'*90}")
    print(" MATHEMATICAL REALITY")
    print(f"{'═'*90}")
    print(f"\n  Total combinations: {total_combos:,}")
    print(f"  Winning odds: 1 in {total_combos:,}")
    print(f"  Probability: {probability:.12f} ({probability*100:.10f}%)")
    
    # Expected value
    ticket = 2.50
    jackpot = 2_500_000
    expected = (probability * jackpot) - ticket
    
    print(f"\n{'═'*90}")
    print(" THE ANSWER")
    print(f"{'═'*90}")
    
    print(f"\n  🎯 WINNING PROBABILITY:")
    print(f"     Random selection:     1 in {total_combos:,}")
    print(f"     Statistical system:   1 in {total_combos:,}")
    print(f"     {'─'*45}")
    print(f"     Improvement: 0.000000% (ZERO)")
    
    print(f"\n  💰 EXPECTED VALUE:")
    print(f"     Ticket cost: CHF {ticket:.2f}")
    print(f"     Expected win: CHF {probability * jackpot:.2f}")
    print(f"     Net value: CHF {expected:.2f}")
    print(f"     ⚠️  Average LOSS: CHF {abs(expected):.2f} per ticket")
    
    total_cost = total_combos * ticket
    print(f"\n  🔢 TO GUARANTEE WIN:")
    print(f"     Buy all combos: CHF {total_cost:,.0f}")
    print(f"     Average jackpot: CHF {jackpot:,}")
    print(f"     Net result: CHF {jackpot - total_cost:+,.0f}")
    print(f"     ⚠️  Still lose ~CHF 10.6M!")
    
    print(f"\n{'═'*90}")
    print(" WHY NO IMPROVEMENT?")
    print(f"{'═'*90}")
    print("\n  • Each draw is independent and random")
    print("  • Past results don't affect future draws")
    print("  • ALL combinations have EQUAL probability")
    print(f"  • You pick 1 from {total_combos:,} possibilities")
    print("  • Statistics describes past, not future")
    
    print(f"\n{'═'*90}")
    print(" WHAT THE SYSTEM DOES")
    print(f"{'═'*90}")
    print("\n  ✅ BENEFITS:")
    print("     • Better balanced combinations")
    print("     • Avoids unrealistic patterns")
    print("     • Removes human biases")
    print("     • Educational value")
    
    print("\n  ❌ DOES NOT:")
    print("     • Increase winning odds")
    print("     • Predict future draws")
    print("     • Beat the math")
    
    print(f"\n{'═'*90}")
    print(" PERSPECTIVE")
    print(f"{'═'*90}")
    print(f"\n  1 in {total_combos:,} is same as:")
    print("     • Flipping heads 22 times in a row")
    print(f"     • 1 card from {total_combos/52:,.0f} decks")
    
    print("\n  Things MORE likely:")
    print("     • Lightning: 1 in 500,000 (10x)")
    print("     • Hole-in-one: 1 in 12,000 (437x)")
    print("     • Pro athlete: 1 in 22,000 (238x)")
    
    print(f"\n{'═'*90}")
    print(" VERDICT")
    print(f"{'═'*90}")
    print("\n  ❓ Better odds? ❌ NO (0.000000%)")
    print("  ❓ Better quality? ✅ YES")
    print("  ❓ Use it? ✅ If playing anyway")
    print("  ❓ Get rich? ❌ NO")
    
    print(f"\n{'─'*90}")
    print("  Bottom line: Same odds, better quality. Play responsibly!")
    print(f"{'─'*90}")
    
    print(f"\n[{ts()}] Complete (instant)!")
    print("=" * 90 + "\n")


if __name__ == "__main__":
    main()
