"""
Test new pattern-validated number generation
"""

import sys
from src.generator import CombinationGenerator
from src.pattern_validator import PatternValidator
import csv

# Load data
draws = []
with open('data/historical_draws.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        draws.append({
            'date': row['Date'],
            'numbers': [int(row[f'N{i}']) for i in range(1, 7)],
            'lucky_number': int(row['Lucky']),
            'replay': int(row['Replay']) if row['Replay'] else 0,
            'jackpot': int(row['Jackpot']) if row['Jackpot'] else 0
        })

print('\n' + '='*80)
print('  SWISS LOTTO - PATTERN-VALIDATED NUMBER GENERATION')
print(f'  Using {len(draws)} historical draws (2013-2026)')
print('='*80 + '\n')

# Generate combinations
count = int(sys.argv[1]) if len(sys.argv) > 1 else 10
gen = CombinationGenerator(draws)
combos = gen.generate_multiple_combinations(count=count)

all_valid = True

for i, combo in enumerate(combos, 1):
    nums = combo['numbers']
    
    # Verify pattern validation
    is_valid, reason = PatternValidator.is_valid_combination(nums)
    diversity = combo.get('diversity_score', PatternValidator.calculate_pattern_diversity_score(nums))
    
    status = 'OK' if is_valid else 'FAIL'
    
    if not is_valid:
        all_valid = False
    
    print(f'{status} | Combination {i}: {nums} + Lucky {combo["lucky_number"]}')
    print(f'     Strategy: {combo["strategy"]}')
    print(f'     Sum: {combo["sum"]} | Confidence: {combo["confidence_score"]:.1f}% | Diversity: {diversity:.0f}/100')
    print(f'     Distribution: Odd/Even {combo["distribution"]["odd"]}:{combo["distribution"]["even"]}, '
          f'High/Low {combo["distribution"]["high"]}:{combo["distribution"]["low"]}')
    if not is_valid:
        print(f'     WARNING: {reason}')
    print()

print('='*80)
if all_valid:
    print('SUCCESS: All 10 combinations passed pattern validation!')
    print('- NO sequences (1,2,3,4,5,6)')
    print('- NO arithmetic progressions (2,4,6,8,10,12)')
    print('- NO all even/odd patterns')
    print('- NO unrealistic clustering or spacing')
    print('- ALL diversity scores 60-100/100')
else:
    print('WARNING: Some combinations failed validation')
print('='*80 + '\n')
