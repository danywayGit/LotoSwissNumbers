"""
Pattern Validator - Exclude unrealistic lottery combinations
Filters out patterns that are statistically unlikely to occur naturally
"""

from typing import List, Tuple, Optional


class PatternValidator:
    """
    Validates lottery combinations to exclude unrealistic patterns
    """
    
    @staticmethod
    def is_valid_combination(numbers: List[int], lucky: Optional[int] = None) -> Tuple[bool, str]:
        """
        Check if a combination is valid (not an unrealistic pattern)
        Returns: (is_valid, reason_if_invalid)
        """
        if len(numbers) != 6:
            return False, "Must have exactly 6 numbers"
        
        sorted_nums = sorted(numbers)
        
        # Check 1: Sequential ascending (1,2,3,4,5,6 or 20,21,22,23,24,25)
        if PatternValidator._is_sequential_ascending(sorted_nums):
            return False, f"Sequential ascending: {sorted_nums}"
        
        # Check 2: Sequential descending (just reverse check)
        if PatternValidator._is_sequential_descending(numbers):
            return False, f"Sequential descending: {numbers}"
        
        # Check 3: Arithmetic progression with step > 1 (2,4,6,8,10,12 or 5,10,15,20,25,30)
        if PatternValidator._is_arithmetic_progression(sorted_nums):
            step = sorted_nums[1] - sorted_nums[0]
            return False, f"Arithmetic progression (step={step}): {sorted_nums}"
        
        # Check 4: All even or all odd
        if PatternValidator._is_all_same_parity(sorted_nums):
            parity = "even" if sorted_nums[0] % 2 == 0 else "odd"
            return False, f"All {parity} numbers: {sorted_nums}"
        
        # Check 5: All from same decade (all 10-19, or all 20-29, etc.)
        if PatternValidator._is_same_decade(sorted_nums):
            decade = (sorted_nums[0] // 10) * 10
            return False, f"All from {decade}s: {sorted_nums}"
        
        # Check 6: Numbers too clustered (all within 10-number range)
        if PatternValidator._is_too_clustered(sorted_nums, max_range=10):
            return False, f"Too clustered (range {sorted_nums[-1] - sorted_nums[0]}): {sorted_nums}"
        
        # Check 7: Numbers too spread (all gaps > 8)
        if PatternValidator._is_too_spread(sorted_nums, min_gap=8):
            return False, f"Too spread out (all gaps > 8): {sorted_nums}"
        
        # Check 8: Multiples of same number (6,12,18,24,30,36)
        if PatternValidator._is_all_multiples(sorted_nums):
            divisor = PatternValidator._find_common_divisor(sorted_nums)
            return False, f"All multiples of {divisor}: {sorted_nums}"
        
        # Check 9: Palindrome pattern (1,2,3,3,2,1 or similar)
        if PatternValidator._is_palindrome(sorted_nums):
            return False, f"Palindrome pattern: {sorted_nums}"
        
        # Check 10: All numbers end with same digit (1,11,21,31,41 or 2,12,22,32,42)
        if PatternValidator._has_same_last_digit(sorted_nums):
            from collections import Counter
            last_digits = [n % 10 for n in sorted_nums]
            most_common = Counter(last_digits).most_common(1)[0]
            return False, f"Too many end with {most_common[0]} ({most_common[1]}/6): {sorted_nums}"
        
        # All checks passed
        return True, "Valid combination"
    
    @staticmethod
    def _is_sequential_ascending(numbers: List[int]) -> bool:
        """Check if numbers form a sequence like 1,2,3,4,5,6"""
        for i in range(len(numbers) - 1):
            if numbers[i+1] - numbers[i] != 1:
                return False
        return True
    
    @staticmethod
    def _is_sequential_descending(numbers: List[int]) -> bool:
        """Check if numbers form descending sequence"""
        for i in range(len(numbers) - 1):
            if numbers[i] - numbers[i+1] != 1:
                return False
        return True
    
    @staticmethod
    def _is_arithmetic_progression(numbers: List[int]) -> bool:
        """Check if numbers form arithmetic progression (2,4,6,8 or 5,10,15,20)"""
        if len(numbers) < 2:
            return False
        
        step = numbers[1] - numbers[0]
        if step <= 1:  # Step of 1 is sequential (already checked)
            return False
        
        for i in range(len(numbers) - 1):
            if numbers[i+1] - numbers[i] != step:
                return False
        return True
    
    @staticmethod
    def _is_all_same_parity(numbers: List[int]) -> bool:
        """Check if all numbers are even or all odd"""
        parities = [n % 2 for n in numbers]
        return len(set(parities)) == 1
    
    @staticmethod
    def _is_same_decade(numbers: List[int]) -> bool:
        """Check if all numbers from same decade (10-19, 20-29, etc.)"""
        decades = [n // 10 for n in numbers]
        return len(set(decades)) == 1
    
    @staticmethod
    def _is_too_clustered(numbers: List[int], max_range: int = 10) -> bool:
        """Check if all numbers within a small range"""
        return (numbers[-1] - numbers[0]) < max_range
    
    @staticmethod
    def _is_too_spread(numbers: List[int], min_gap: int = 8) -> bool:
        """Check if all gaps between consecutive numbers are too large"""
        gaps = [numbers[i+1] - numbers[i] for i in range(len(numbers) - 1)]
        return all(gap >= min_gap for gap in gaps)
    
    @staticmethod
    def _is_all_multiples(numbers: List[int]) -> bool:
        """Check if all numbers are multiples of same number > 1"""
        if 0 in numbers:
            return False
        
        # Find GCD of all numbers
        from math import gcd
        result = numbers[0]
        for n in numbers[1:]:
            result = gcd(result, n)
        
        return result > 1
    
    @staticmethod
    def _find_common_divisor(numbers: List[int]) -> int:
        """Find the GCD of all numbers"""
        from math import gcd
        result = numbers[0]
        for n in numbers[1:]:
            result = gcd(result, n)
        return result
    
    @staticmethod
    def _is_palindrome(numbers: List[int]) -> bool:
        """Check if numbers form a palindrome pattern"""
        return numbers == numbers[::-1]
    
    @staticmethod
    def _has_same_last_digit(numbers: List[int]) -> bool:
        """Check if all numbers end with same digit"""
        last_digits = [n % 10 for n in numbers]
        # Check if at least 5 of 6 end with same digit (too suspicious)
        from collections import Counter
        counts = Counter(last_digits)
        most_common_count = counts.most_common(1)[0][1]
        return most_common_count >= 5  # Changed from == 6 to >= 5
    
    @staticmethod
    def calculate_pattern_diversity_score(numbers: List[int]) -> float:
        """
        Calculate how diverse/random a combination appears (0-100)
        Higher score = more diverse/realistic
        """
        if len(numbers) != 6:
            return 0.0
        
        sorted_nums = sorted(numbers)
        score = 100.0
        
        # Penalty for sequential patterns (even partial)
        consecutive_count = 0
        for i in range(len(sorted_nums) - 1):
            if sorted_nums[i+1] - sorted_nums[i] == 1:
                consecutive_count += 1
        if consecutive_count > 0:
            score -= consecutive_count * 10  # -10 per consecutive pair
        
        # Penalty for same parity
        even_count = sum(1 for n in sorted_nums if n % 2 == 0)
        parity_ratio = max(even_count, 6 - even_count) / 6.0
        if parity_ratio > 0.83:  # More than 5/6 same parity
            score -= 20
        
        # Penalty for clustering
        range_span = sorted_nums[-1] - sorted_nums[0]
        if range_span < 15:
            score -= (15 - range_span) * 2
        
        # Penalty for decade concentration
        decades = [n // 10 for n in sorted_nums]
        decade_diversity = len(set(decades))
        if decade_diversity < 3:
            score -= (3 - decade_diversity) * 10
        
        # Bonus for good distribution
        gaps = [sorted_nums[i+1] - sorted_nums[i] for i in range(len(sorted_nums) - 1)]
        gap_variance = sum((g - sum(gaps)/len(gaps))**2 for g in gaps) / len(gaps)
        if gap_variance < 10:  # Too uniform gaps
            score -= 10
        
        # Bonus for last digit diversity
        last_digits = [n % 10 for n in sorted_nums]
        last_digit_diversity = len(set(last_digits))
        score += last_digit_diversity * 2
        
        return max(0.0, min(100.0, score))
    
    @staticmethod
    def explain_pattern(numbers: List[int]) -> str:
        """
        Provide human-readable explanation of why a combination might be unrealistic
        """
        sorted_nums = sorted(numbers)
        issues = []
        
        if PatternValidator._is_sequential_ascending(sorted_nums):
            issues.append("⚠️  Pure sequence (e.g., 1,2,3,4,5,6)")
        
        if PatternValidator._is_arithmetic_progression(sorted_nums):
            step = sorted_nums[1] - sorted_nums[0]
            issues.append(f"⚠️  Arithmetic progression with step {step}")
        
        if PatternValidator._is_all_same_parity(sorted_nums):
            parity = "EVEN" if sorted_nums[0] % 2 == 0 else "ODD"
            issues.append(f"⚠️  All {parity} numbers")
        
        if PatternValidator._is_same_decade(sorted_nums):
            decade = (sorted_nums[0] // 10) * 10
            issues.append(f"⚠️  All from {decade}-{decade+9} range")
        
        if PatternValidator._is_too_clustered(sorted_nums):
            range_span = sorted_nums[-1] - sorted_nums[0]
            issues.append(f"⚠️  Too clustered (range: {range_span})")
        
        if PatternValidator._is_all_multiples(sorted_nums):
            divisor = PatternValidator._find_common_divisor(sorted_nums)
            issues.append(f"⚠️  All multiples of {divisor}")
        
        if PatternValidator._has_same_last_digit(sorted_nums):
            last_digit = sorted_nums[0] % 10
            issues.append(f"⚠️  All end with digit {last_digit}")
        
        score = PatternValidator.calculate_pattern_diversity_score(sorted_nums)
        
        if issues:
            return "\n".join(issues) + f"\n📊 Diversity score: {score:.1f}/100"
        else:
            return f"✅ No obvious patterns detected\n📊 Diversity score: {score:.1f}/100"


def test_patterns():
    """Test the pattern validator with known patterns"""
    test_cases = [
        # (numbers, expected_valid, description)
        ([1, 2, 3, 4, 5, 6], False, "Sequential ascending"),
        ([6, 5, 4, 3, 2, 1], False, "Sequential descending"),
        ([2, 4, 6, 8, 10, 12], False, "Even arithmetic progression"),
        ([5, 10, 15, 20, 25, 30], False, "Multiples of 5"),
        ([1, 11, 21, 31, 41, 42], False, "All end with 1 (except last)"),
        ([11, 12, 13, 14, 15, 16], False, "Same decade"),
        ([2, 8, 14, 23, 31, 39], True, "Good distribution"),
        ([7, 13, 22, 29, 35, 41], True, "Mixed pattern"),
        ([3, 6, 9, 12, 15, 18], False, "Multiples of 3"),
        ([10, 11, 12, 13, 14, 15], False, "Sequential in 10s"),
    ]
    
    print("\n" + "="*70)
    print("PATTERN VALIDATOR TEST SUITE")
    print("="*70 + "\n")
    
    passed = 0
    failed = 0
    
    for numbers, expected_valid, description in test_cases:
        is_valid, reason = PatternValidator.is_valid_combination(numbers)
        score = PatternValidator.calculate_pattern_diversity_score(numbers)
        
        status = "✅ PASS" if is_valid == expected_valid else "❌ FAIL"
        if is_valid == expected_valid:
            passed += 1
        else:
            failed += 1
        
        print(f"{status} | {description}")
        print(f"   Numbers: {numbers}")
        print(f"   Expected: {'Valid' if expected_valid else 'Invalid'}")
        print(f"   Got: {'Valid' if is_valid else reason}")
        print(f"   Diversity score: {score:.1f}/100")
        print()
    
    print("="*70)
    print(f"Results: {passed} passed, {failed} failed")
    print("="*70 + "\n")


if __name__ == "__main__":
    test_patterns()
