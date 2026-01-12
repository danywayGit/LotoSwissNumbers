"""
Quick demo of pattern exclusion system
Shows before/after comparison
"""

from src.pattern_validator import PatternValidator


def demo_pattern_detection():
    """Demonstrate pattern detection capabilities"""
    
    print("\n" + "="*80)
    print(" PATTERN EXCLUSION DEMO - Swiss Lotto Number Generator")
    print("="*80 + "\n")
    
    print("This system automatically blocks unrealistic patterns that people")
    print("commonly play but rarely occur in actual lottery drawings.\n")
    
    # Bad patterns people play
    bad_patterns = [
        ([1, 2, 3, 4, 5, 6], "Birthday sequence (most played combo!)"),
        ([2, 4, 6, 8, 10, 12], "Even numbers only"),
        ([7, 14, 21, 28, 35, 42], "Multiples of 7"),
        ([5, 10, 15, 20, 25, 30], "Multiples of 5"),
        ([20, 21, 22, 23, 24, 25], "Consecutive numbers in 20s"),
        ([1, 11, 21, 31, 41, 42], "Numbers ending with 1"),
    ]
    
    print("❌ BLOCKED PATTERNS (Unrealistic)")
    print("-" * 80)
    
    for numbers, description in bad_patterns:
        is_valid, reason = PatternValidator.is_valid_combination(numbers)
        score = PatternValidator.calculate_pattern_diversity_score(numbers)
        
        print(f"\n{numbers}")
        print(f"  Description: {description}")
        print(f"  Status: {'ALLOWED' if is_valid else 'BLOCKED'}")
        print(f"  Reason: {reason}")
        print(f"  Diversity Score: {score:.0f}/100")
    
    print("\n\n✅ ALLOWED PATTERNS (Realistic)")
    print("-" * 80)
    
    # Good patterns that look random
    good_patterns = [
        ([2, 8, 14, 23, 31, 39], "Well distributed"),
        ([7, 13, 22, 29, 35, 41], "Mixed odd/even, good spread"),
        ([3, 11, 19, 27, 33, 40], "Natural-looking pattern"),
        ([5, 12, 20, 28, 34, 42], "Diverse decades"),
        ([4, 9, 18, 25, 32, 38], "Random appearance"),
    ]
    
    for numbers, description in good_patterns:
        is_valid, reason = PatternValidator.is_valid_combination(numbers)
        score = PatternValidator.calculate_pattern_diversity_score(numbers)
        
        print(f"\n{numbers}")
        print(f"  Description: {description}")
        print(f"  Status: {'ALLOWED' if is_valid else 'BLOCKED'}")
        print(f"  Diversity Score: {score:.0f}/100")
        
        # Show distribution
        sum_val = sum(numbers)
        odd_count = sum(1 for n in numbers if n % 2 == 1)
        even_count = 6 - odd_count
        range_span = numbers[-1] - numbers[0]
        
        print(f"  Sum: {sum_val}, Odd/Even: {odd_count}:{even_count}, Range: {range_span}")
    
    print("\n" + "="*80)
    print(" PATTERN ANALYSIS")
    print("="*80 + "\n")
    
    # Detailed analysis of one bad and one good
    print("📊 Comparing TWO combinations:\n")
    
    bad_combo = [2, 4, 6, 8, 10, 12]
    good_combo = [2, 8, 14, 23, 31, 39]
    
    print(f"❌ BAD: {bad_combo}")
    print(PatternValidator.explain_pattern(bad_combo))
    print()
    
    print(f"✅ GOOD: {good_combo}")
    print(PatternValidator.explain_pattern(good_combo))
    print()
    
    print("="*80)
    print(" WHY THIS MATTERS")
    print("="*80 + "\n")
    
    print("While ALL combinations have the same odds (1 in 31,474,716), the")
    print("pattern exclusion system helps you:")
    print()
    print("  1. Avoid combinations that millions of others play")
    print("  2. Get combinations that LOOK like real lottery draws")
    print("  3. Reduce chance of splitting jackpot with many winners")
    print("  4. Play statistically realistic number selections")
    print()
    print("The system doesn't increase your odds of winning, but ensures")
    print("your picks are as random-looking as actual lottery machines!")
    print()
    print("="*80 + "\n")


def show_pattern_rules():
    """Show all 10 pattern rules"""
    
    print("\n" + "="*80)
    print(" 10 PATTERN EXCLUSION RULES")
    print("="*80 + "\n")
    
    rules = [
        ("1. Sequential Patterns", "1,2,3,4,5,6 or 20,21,22,23,24,25", "Too ordered"),
        ("2. Arithmetic Progressions", "2,4,6,8,10,12 or 5,10,15,20,25,30", "Constant step size"),
        ("3. Same Parity", "All even or all odd numbers", "No natural mix"),
        ("4. Same Decade", "All from 10-19 or 20-29, etc.", "Too clustered"),
        ("5. Too Clustered", "All within 10-number range", "Narrow spread"),
        ("6. Too Spread", "All gaps > 8 numbers apart", "Too uniform"),
        ("7. Common Multiples", "6,12,18,24,30,36 (all divisible by 6)", "Mathematical pattern"),
        ("8. Palindromes", "1,2,3,3,2,1", "Symmetrical"),
        ("9. Same Last Digit", "1,11,21,31,41 (5+ end with 1)", "Digit repetition"),
        ("10. Partial Consecutive", "4+ consecutive numbers", "Too sequential"),
    ]
    
    for rule_name, example, reason in rules:
        print(f"{rule_name}")
        print(f"  Example: {example}")
        print(f"  Reason: {reason}")
        print()
    
    print("="*80 + "\n")


if __name__ == "__main__":
    demo_pattern_detection()
    show_pattern_rules()
    
    print("\n💡 TIP: Use `python test_pattern_exclusion.py` to run full test suite")
    print("💡 TIP: Check PATTERN_EXCLUSION.md for complete documentation\n")
