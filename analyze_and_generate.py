"""Analyze real data and generate optimized combinations."""

import csv
from datetime import datetime
from src.generator import CombinationGenerator
from src.statistics import LottoStatistics

def load_real_draws(filepath='data/historical_draws.csv'):
    """Load draws from CSV."""
    draws = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['Date']:  # Skip empty dates
                draws.append({
                    'date': datetime.strptime(row['Date'], '%Y-%m-%d').date(),
                    'numbers': [int(row[f'N{i}']) for i in range(1, 7)],
                    'lucky_number': int(row['Lucky']),
                    'replay_number': int(row['Replay']),
                    'jackpot': int(row['Jackpot'])
                })
    return draws

print("\n" + "="*80)
print("SWISS LOTTO ANALYSIS - Real Historical Data")
print("="*80)

# Load real data
draws = load_real_draws()
print(f"\n✓ Loaded {len(draws)} real draws")
print(f"  Date range: {draws[-1]['date']} to {draws[0]['date']}")

# Initialize generator with real data
generator = CombinationGenerator(draws)
stats = LottoStatistics(draws)

# Display comprehensive statistics
print("\n" + "="*80)
print("STATISTICAL ANALYSIS")
print("="*80)

comp_stats = stats.get_comprehensive_stats()

print(f"\n🔥 HOT Numbers (most frequent):")
print(f"   {', '.join(map(str, comp_stats['hot_numbers']))}")

print(f"\n❄️  COLD Numbers (least frequent):")
print(f"   {', '.join(map(str, comp_stats['cold_numbers']))}")

print(f"\n⏰ OVERDUE Numbers (longest since last appearance):")
overdue_sorted = sorted(comp_stats['overdue'].items(), key=lambda x: x[1], reverse=True)[:10]
for num, days in overdue_sorted:
    print(f"   {num:2d}: {days} draws ago")

print(f"\n📊 Sum Statistics:")
sum_stats = stats.get_sum_statistics()
print(f"   Mean: {sum_stats['mean']:.1f}")
print(f"   Std Dev: {sum_stats['std']:.1f}")
print(f"   Range: {sum_stats['min']} - {sum_stats['max']}")
print(f"   Optimal target: {sum_stats['mean']:.0f} ± {sum_stats['std']:.0f}")

# Generate optimized combinations
print("\n" + "="*80)
print("OPTIMIZED COMBINATIONS")
print("="*80)
print("Generated using real historical patterns and statistics")
print("Excludes all previous winning combinations\n")

combos = generator.generate_multiple_combinations(count=10, strategies=['balanced', 'pattern', 'statistical', 'optimized'])

for i, combo_data in enumerate(combos, 1):
    print(f"\n🎯 Combination {i}: {combo_data['numbers']} + Lucky: {combo_data['lucky_number']}")
    print(f"   Strategy: {combo_data['strategy']}")
    print(f"   Sum: {combo_data['sum']} (target: {sum_stats['mean']:.0f})")
    print(f"   Distribution: Odd/Even {combo_data['distribution']['odd']}:{combo_data['distribution']['even']}, "
          f"High/Low {combo_data['distribution']['high']}:{combo_data['distribution']['low']}")
    print(f"   Confidence: {combo_data['confidence_score']}%")
    
    # Check if this combination ever won
    is_previous_winner = any(
        set(combo_data['numbers']) == set(draw['numbers']) 
        for draw in draws
    )
    
    if is_previous_winner:
        print(f"   ⚠️  WARNING: This combination has won before!")
    else:
        print(f"   ✓ Fresh combination (never won)")

print("\n" + "="*80)
print("BEST NUMBERS TO PLAY")
print("="*80)

# Get top scored numbers
from src.statistics import NumberScorer
scorer = NumberScorer(stats)
top_numbers = scorer.get_top_numbers(15)

print("\n🏆 Top 15 Numbers by Combined Score:")
for i, (num, score) in enumerate(top_numbers, 1):
    freq_data = comp_stats['frequency'].get(num, {})
    freq = freq_data.get('count', 0) if isinstance(freq_data, dict) else freq_data
    print(f"   {i:2d}. Number {num:2d}: Score {score:.2f} (appeared {freq} times)")

print("\n💡 RECOMMENDATION:")
print("   Build your combinations using numbers from the top 15 list")
print("   Mix hot, cold, and overdue numbers for balance")
print("   Target sum around", int(sum_stats['mean']))
print("\n" + "="*80)
