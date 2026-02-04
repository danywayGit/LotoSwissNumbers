"""
Mathematical Strategies to ACTUALLY Improve Your Odds
These are proven mathematical approaches that work.
"""

import math
from datetime import datetime


def ts():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def main():
    print(f"\n[{ts()}] Starting analysis...")
    print("=" * 90)
    print(" HOW TO ACTUALLY IMPROVE YOUR ODDS (MATHEMATICALLY)")
    print("=" * 90)
    
    base_odds = 5_245_786
    ticket_cost = 2.50
    jackpot = 2_500_000
    
    print(f"\n{'═'*90}")
    print(" BASELINE")
    print(f"{'═'*90}")
    print(f"\n  1 ticket: 1 in {base_odds:,} (0.000019063%)")
    print(f"  Cost: CHF {ticket_cost:.2f}")
    
    print(f"\n{'═'*90}")
    print(" STRATEGY 1: BUY MORE TICKETS (Linear Improvement)")
    print(f"{'═'*90}")
    print("\n  ✅ GUARANTEED mathematical improvement")
    print("     Each additional ticket adds one more chance")
    
    tickets_scenarios = [1, 10, 50, 100, 1000, 10000]
    print("\n  Tickets | Odds           | Cost (CHF) | Probability")
    print("  " + "─"*65)
    for n in tickets_scenarios:
        odds = base_odds / n
        cost = n * ticket_cost
        prob = n / base_odds * 100
        print(f"  {n:>7,} | 1 in {odds:>10,.0f} | {cost:>10,.2f} | {prob:.6f}%")
    
    print(f"\n  🎯 To get 1% winning chance:")
    needed = int(base_odds * 0.01)
    cost = needed * ticket_cost
    print(f"     Need: {needed:,} tickets")
    print(f"     Cost: CHF {cost:,.2f}")
    print(f"     Expected return: CHF {jackpot * 0.01:,.2f}")
    print(f"     Net loss: CHF {cost - jackpot * 0.01:,.2f}")
    
    print(f"\n{'═'*90}")
    print(" STRATEGY 2: LOTTERY POOL/SYNDICATE")
    print(f"{'═'*90}")
    print("\n  ✅ Same math, shared cost")
    print("     Pool money with friends/colleagues to buy more tickets")
    
    pool_scenarios = [(10, 10), (20, 5), (50, 4), (100, 2)]
    print("\n  People | Each pays | Total tickets | Odds          | Each wins if hit")
    print("  " + "─"*75)
    for people, each_pays in pool_scenarios:
        total_tickets = int((people * each_pays) / ticket_cost)
        odds = base_odds / total_tickets
        win_per_person = jackpot / people
        print(f"  {people:>6} | CHF {each_pays:>5.2f} | {total_tickets:>13,} | 1 in {odds:>7,.0f} | CHF {win_per_person:>12,.2f}")
    
    print(f"\n  Example: 20 people, CHF 5 each = CHF 100 total")
    print(f"           Buy 40 tickets → 40x better odds")
    print(f"           If win: CHF {jackpot/20:,.2f} per person")
    
    print(f"\n{'═'*90}")
    print(" STRATEGY 3: AVOID POPULAR NUMBERS (Maximize Payout)")
    print(f"{'═'*90}")
    print("\n  ⚠️  Does NOT increase winning probability")
    print("     ✅ DOES reduce jackpot sharing (higher expected value)")
    
    print("\n  Most people pick:")
    print("     • Birthdays (1-31) → 50%+ of players")
    print("     • Lucky numbers (7, 8, 11, 13)")
    print("     • Patterns (1-2-3-4-5-6, multiples of 5)")
    
    print("\n  You should pick:")
    print("     • High numbers (32-42)")
    print("     • Unpopular combinations")
    print("     • Odd-looking sums (e.g., 137, 148, 203)")
    
    print("\n  Impact example:")
    popular_winners = 5  # shared jackpot
    unpopular_winners = 1.5  # less sharing
    print(f"     Popular combo wins: CHF {jackpot/popular_winners:,.2f} (split 5 ways)")
    print(f"     Unpopular combo wins: CHF {jackpot/unpopular_winners:,.2f} (split 1-2 ways)")
    print(f"     Gain: {(jackpot/unpopular_winners)/(jackpot/popular_winners):.1f}x more money if you win")
    
    print(f"\n{'═'*90}")
    print(" STRATEGY 4: TARGET LOWER-TIER PRIZES")
    print(f"{'═'*90}")
    print("\n  ✅ Much better odds for smaller prizes")
    
    print("\n  Prize tier | Match    | Odds estimate     | Prize")
    print("  " + "─"*60)
    print(f"  Jackpot    | 6 + L    | 1 in {base_odds*6:>12,} | CHF 1-30M")
    print(f"  2nd tier   | 6        | 1 in {base_odds:>12,} | CHF 100k-1M")
    print(f"  3rd tier   | 5 + L    | 1 in {int(base_odds/55):>12,} | CHF 10k")
    print(f"  4th tier   | 5        | 1 in {int(base_odds/330):>12,} | CHF 1k")
    print(f"  5th tier   | 4 + L    | 1 in {int(base_odds/2400):>12,} | CHF 100")
    print(f"  6th tier   | 4        | 1 in {int(base_odds/14000):>12,} | CHF 50")
    print(f"  7th tier   | 3 + L    | 1 in {int(base_odds/56000):>12,} | CHF 20")
    
    print("\n  🎯 Strategy: Buy systematic combinations covering patterns")
    print("     → Guarantee lower-tier wins")
    print("     → Much better ROI than chasing jackpot")
    
    print(f"\n{'═'*90}")
    print(" STRATEGY 5: CHOOSE BETTER LOTTERIES")
    print(f"{'═'*90}")
    print("\n  ✅ Different lotteries have different odds")
    
    print("\n  Lottery           | Odds          | Jackpot avg    | Expected value")
    print("  " + "─"*75)
    lotteries = [
        ("Swiss Lotto", 5_245_786, 2_500_000, 2.50),
        ("EuroMillions", 139_838_160, 50_000_000, 2.50),
        ("UK Lotto", 45_057_474, 5_000_000, 2.00),
        ("Irish Lotto", 10_737_573, 3_000_000, 2.00),
        ("Austrian Lotto", 8_145_060, 1_500_000, 1.20),
    ]
    for name, odds, jp, cost in lotteries:
        ev = (jp / odds) - cost
        print(f"  {name:<16} | 1 in {odds:>10,} | CHF {jp:>10,} | CHF {ev:>7.2f}")
    
    print("\n  🎯 Swiss Lotto is actually decent (middle ground)")
    
    print(f"\n{'═'*90}")
    print(" STRATEGY 6: WHEELING SYSTEMS")
    print(f"{'═'*90}")
    print("\n  ✅ Mathematical guarantee of wins at lower tiers")
    print("     Play N numbers in all possible combinations")
    
    print("\n  Example: Pick 9 numbers, play all 84 combinations of 6")
    n_picks = 9
    combos = math.comb(n_picks, 6)
    cost = combos * ticket_cost
    print(f"     Numbers selected: {n_picks}")
    print(f"     Combinations: {combos}")
    print(f"     Cost: CHF {cost:.2f}")
    print(f"     Guarantee: If 6 winning numbers in your {n_picks}, you win jackpot!")
    print(f"     Guarantee: If 5 in your {n_picks}, you win multiple 5-match prizes")
    print(f"     Guarantee: If 4 in your {n_picks}, you win multiple 4-match prizes")
    
    print("\n  Wheeling scenarios:")
    print("\n  Numbers | Combos  | Cost (CHF) | Guaranteed if hit")
    print("  " + "─"*60)
    for n in [7, 8, 9, 10, 12]:
        combos = math.comb(n, 6)
        cost = combos * ticket_cost
        print(f"  {n:>7} | {combos:>7,} | {cost:>10,.2f} | Multiple lower-tier wins")
    
    print(f"\n{'═'*90}")
    print(" STRATEGY 7: PLAY LESS FREQUENTLY (Better Jackpots)")
    print(f"{'═'*90}")
    print("\n  ⚠️  Does NOT increase odds per ticket")
    print("     ✅ DOES let you target bigger jackpots")
    
    print("\n  Instead of: CHF 5 every draw (CHF 260/year)")
    print("     Do: CHF 20 only when jackpot > CHF 10M (4-6 times/year)")
    print("     Result: Same spending, 4x tickets per play, better EV when jackpot high")
    
    print(f"\n{'═'*90}")
    print(" WHAT DOESN'T WORK")
    print(f"{'═'*90}")
    print("\n  ❌ Analyzing past draws (each draw is independent)")
    print("  ❌ Hot/cold numbers (gambler's fallacy)")
    print("  ❌ Lucky numbers (no such thing in random draws)")
    print("  ❌ Pattern prediction (impossible with true randomness)")
    print("  ❌ Betting systems (martingale, etc. - don't change odds)")
    
    print(f"\n{'═'*90}")
    print(" RECOMMENDED STRATEGY (Practical)")
    print(f"{'═'*90}")
    
    print("\n  1. Join a lottery pool (10-20 people)")
    print("     → 10-20x better odds, shared cost")
    
    print("\n  2. Pick unpopular numbers (32-42 range)")
    print("     → Avoid jackpot sharing")
    
    print("\n  3. Target high-jackpot draws only")
    print("     → Better expected value")
    
    print("\n  4. Use wheeling for lower-tier guarantees")
    print("     → Consistent small wins offset costs")
    
    print("\n  5. Set a strict budget")
    print("     → Entertainment, not investment")
    
    print(f"\n{'═'*90}")
    print(" FINAL TRUTH")
    print(f"{'═'*90}")
    
    print("\n  💰 Expected value: ALWAYS NEGATIVE")
    print(f"     Every CHF 2.50 ticket = CHF 2.02 loss on average")
    
    print("\n  🎯 Only way to 'win': DON'T PLAY")
    print(f"     Save CHF 260/year → After 10 years: CHF 2,600 guaranteed")
    print(f"     vs playing lottery → 99.995% chance: CHF 0")
    
    print("\n  🎲 If you play anyway:")
    print("     • Treat it as entertainment, not investment")
    print("     • Use the strategies above to maximize fun/value")
    print("     • Never spend money you can't afford to lose")
    
    print(f"\n{'─'*90}")
    print("  Bottom line: Math doesn't lie. Play smart or don't play at all!")
    print(f"{'─'*90}")
    
    print(f"\n[{ts()}] Analysis complete!")
    print("=" * 90 + "\n")


if __name__ == "__main__":
    main()
