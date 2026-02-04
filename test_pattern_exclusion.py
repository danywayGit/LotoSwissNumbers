"""
Test pattern exclusion in number generation
"""

from src.pattern_validator import PatternValidator
from src.generator import CombinationGenerator
from src.scraper import SwissLottoScraper
import json


def test_pattern_validator():
    """Test all pattern validation rules"""
    print("\n" + "="*80)
    print("🔍 PATTERN VALIDATOR TESTS")
    print("="*80 + "\n")
    
    test_cases = [
        # Sequences
        ([1, 2, 3, 4, 5, 6], False, "Pure sequence 1-6"),
        ([20, 21, 22, 23, 24, 25], False, "Pure sequence 20-25"),
        ([6, 5, 4, 3, 2, 1], False, "Reverse sequence"),
        
        # Arithmetic progressions
        ([2, 4, 6, 8, 10, 12], False, "Even numbers (+2)"),
        ([1, 3, 5, 7, 9, 11], False, "Odd numbers (+2)"),
        ([5, 10, 15, 20, 25, 30], False, "Multiples of 5"),
        ([3, 6, 9, 12, 15, 18], False, "Multiples of 3"),
        ([7, 14, 21, 28, 35, 42], False, "Multiples of 7"),
        
        # All same parity
        ([2, 8, 16, 24, 32, 40], False, "All even"),
        ([1, 7, 13, 19, 25, 31], False, "All odd"),
        
        # Same decade
        ([10, 11, 12, 13, 14, 15], False, "All in 10s"),
        ([20, 21, 22, 23, 24, 26], False, "All in 20s"),
        
        # Too clustered
        ([30, 31, 32, 33, 34, 35], False, "Too clustered (range 5)"),
        ([15, 16, 18, 19, 20, 21], False, "Too clustered (range 6)"),
        
        # Same last digit
        ([1, 11, 21, 31, 41, 42], False, "5/6 end with 1"),
        ([2, 12, 22, 32, 42, 41], False, "5/6 end with 2"),
        
        # Valid combinations
        ([2, 8, 14, 23, 31, 39], True, "Good distribution"),
        ([3, 11, 19, 27, 33, 40], True, "Mixed pattern"),
        ([7, 13, 22, 29, 35, 41], True, "Well distributed"),
        ([4, 9, 18, 25, 32, 38], True, "Random-looking"),
        ([5, 12, 20, 28, 34, 42], True, "Diverse"),
    ]
    
    passed = 0
    failed = 0
    
    for numbers, should_be_valid, description in test_cases:
        is_valid, reason = PatternValidator.is_valid_combination(numbers)
        score = PatternValidator.calculate_pattern_diversity_score(numbers)
        
        test_passed = (is_valid == should_be_valid)
        status = "✅" if test_passed else "❌"
        
        if test_passed:
            passed += 1
        else:
            failed += 1
        
        print(f"{status} {description}")
        print(f"   {numbers}")
        print(f"   Expected: {'Valid' if should_be_valid else 'Invalid'}")
        print(f"   Result: {'Valid' if is_valid else reason}")
        print(f"   Diversity: {score:.1f}/100")
        print()
    
    print("="*80)
    print(f"Results: {passed} passed, {failed} failed ({passed*100//(passed+failed)}% success)")
    print("="*80 + "\n")
    
    return failed == 0


def test_generator_with_validation():
    """Test that generator excludes unrealistic patterns"""
    print("\n" + "="*80)
    print("🎲 GENERATOR PATTERN EXCLUSION TEST")
    print("="*80 + "\n")
    
    # Load real data
    import csv
    import os
    
    draws = []
    csv_path = "data/historical_draws.csv"
    
    if os.path.exists(csv_path):
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                draws.append({
                    'date': row['Date'],
                    'numbers': [int(row[f'N{i}']) for i in range(1, 7)],
                    'lucky_number': int(row['Lucky']),
                    'replay': int(row['Replay']) if row['Replay'] else 0,
                    'jackpot': int(row['Jackpot']) if row['Jackpot'] else 0
                })
    
    if not draws or len(draws) < 100:
        print("⚠️  Not enough data, generating sample...")
        scraper = SwissLottoScraper()
        draws = scraper.generate_sample_data(500)
    
    print(f"📊 Using {len(draws)} historical draws\n")
    
    # Create generator
    generator = CombinationGenerator(draws)
    
    # Generate multiple combinations
    print("Generating 20 combinations with different strategies...\n")
    
    all_valid = True
    strategies = ['balanced', 'pattern', 'statistical', 'optimized']
    
    for i in range(20):
        strategy = strategies[i % len(strategies)]
        
        if strategy == 'balanced':
            combo = generator.generate_balanced_combination()
        elif strategy == 'pattern':
            combo = generator.generate_pattern_based_combination()
        elif strategy == 'statistical':
            combo = generator.generate_statistical_mean_combination()
        else:
            combo = generator.generate_optimized_combination()
        
        # Validate
        is_valid, reason = PatternValidator.is_valid_combination(combo)
        score = PatternValidator.calculate_pattern_diversity_score(combo)
        
        status = "✅" if is_valid else "❌"
        
        if not is_valid:
            all_valid = False
        
        print(f"{status} Combination {i+1} ({strategy}): {combo}")
        print(f"   Sum: {sum(combo)}, Diversity: {score:.1f}/100")
        if not is_valid:
            print(f"   ⚠️  ISSUE: {reason}")
        print()
    
    print("="*80)
    if all_valid:
        print("✅ SUCCESS: All generated combinations pass pattern validation!")
    else:
        print("❌ FAILED: Some combinations have unrealistic patterns")
    print("="*80 + "\n")
    
    return all_valid


def test_edge_cases():
    """Test edge cases and boundary conditions"""
    print("\n" + "="*80)
    print("⚡ EDGE CASE TESTS")
    print("="*80 + "\n")
    
    edge_cases = [
        # Partial sequences (should be valid)
        ([1, 2, 3, 15, 28, 40], True, "First 3 sequential only"),
        ([5, 18, 24, 25, 26, 38], True, "Middle 3 sequential only"),
        
        # Mixed patterns (should be valid)
        ([2, 4, 8, 16, 32, 42], True, "Powers of 2-ish"),
        ([1, 4, 9, 16, 25, 36], True, "Perfect squares"),
        ([6, 12, 18, 25, 31, 42], True, "Some multiples of 6"),
        
        # Almost patterns (should be valid)
        ([2, 4, 6, 8, 11, 15], True, "Mostly even, not all"),
        ([3, 9, 15, 21, 28, 35], True, "Mostly multiples of 3"),
        ([5, 10, 15, 20, 26, 32], True, "Partial arithmetic progression"),
    ]
    
    all_passed = True
    
    for numbers, should_be_valid, description in edge_cases:
        is_valid, reason = PatternValidator.is_valid_combination(numbers)
        test_passed = (is_valid == should_be_valid)
        status = "✅" if test_passed else "❌"
        
        if not test_passed:
            all_passed = False
        
        print(f"{status} {description}")
        print(f"   {numbers}")
        print(f"   Expected: {'Valid' if should_be_valid else 'Invalid'}, Got: {'Valid' if is_valid else reason}")
        print()
    
    print("="*80)
    if all_passed:
        print("✅ All edge cases handled correctly")
    else:
        print("⚠️  Some edge cases need review")
    print("="*80 + "\n")
    
    return all_passed


def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("🧪 COMPREHENSIVE PATTERN EXCLUSION TEST SUITE")
    print("="*80)
    
    results = {
        'validator': test_pattern_validator(),
        'generator': test_generator_with_validation(),
        'edge_cases': test_edge_cases()
    }
    
    print("\n" + "="*80)
    print("📊 FINAL RESULTS")
    print("="*80)
    
    for test_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{status} - {test_name.upper()}")
    
    all_passed = all(results.values())
    
    print("\n" + "="*80)
    if all_passed:
        print("🎉 ALL TESTS PASSED! Pattern exclusion is working correctly.")
    else:
        print("⚠️  Some tests failed. Review the output above.")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
