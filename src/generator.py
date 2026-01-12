"""Combination generator with intelligent selection and exclusion rules."""

import random
import numpy as np
from typing import List, Dict, Tuple
from itertools import combinations
import sys
sys.path.append('..')
from config import LOTTO_CONFIG, OPTIMAL_PATTERNS, EXCLUSION_RULES
from src.statistics import LottoStatistics, NumberScorer
from src.patterns import PatternDetector, CombinationValidator
from src.pattern_validator import PatternValidator


class CombinationGenerator:
    """Generate optimized lottery combinations based on statistical analysis."""
    
    def __init__(self, draws_data: List[Dict]):
        """
        Initialize generator with historical data.
        
        Args:
            draws_data: List of historical draw dictionaries
        """
        self.draws = draws_data
        self.stats = LottoStatistics(draws_data)
        self.scorer = NumberScorer(self.stats)
        self.detector = PatternDetector(draws_data)
        self.validator = CombinationValidator(draws_data)
        
        # Get statistical thresholds
        sum_stats = self.stats.get_sum_statistics()
        self.sum_mean = sum_stats['mean']
        self.sum_std = sum_stats['std']
        
        # Get patterns
        self.patterns = self.detector.get_all_patterns()
        self.common_pairs = list(self.patterns['common_pairs'].keys())[:30]
    
    def generate_balanced_combination(self, 
                                     hot_count: int = 3,
                                     cold_count: int = 2,
                                     overdue_count: int = 1) -> List[int]:
        """
        Generate a balanced combination using hot, cold, and overdue numbers.
        Automatically excludes unrealistic patterns.
        
        Args:
            hot_count: Number of hot numbers to include
            cold_count: Number of cold numbers to include
            overdue_count: Number of overdue numbers to include
        
        Returns:
            List of 6 numbers (validated to avoid unrealistic patterns)
        """
        max_attempts = 100
        
        for attempt in range(max_attempts):
            comp_stats = self.stats.get_comprehensive_stats()
            
            hot_numbers = comp_stats['hot_numbers']
            cold_numbers = comp_stats['cold_numbers']
            overdue_dict = comp_stats['overdue']
            
            # Get most overdue numbers
            overdue_numbers = sorted(overdue_dict.items(), key=lambda x: x[1], reverse=True)
            overdue_nums = [num for num, _ in overdue_numbers if num not in hot_numbers]
            
            # Select numbers
            selected = []
            
            # Add hot numbers
            selected.extend(random.sample(hot_numbers, min(hot_count, len(hot_numbers))))
            
            # Add cold numbers (avoid duplicates)
            available_cold = [n for n in cold_numbers if n not in selected]
            selected.extend(random.sample(available_cold, min(cold_count, len(available_cold))))
            
            # Add overdue numbers (avoid duplicates)
            available_overdue = [n for n in overdue_nums if n not in selected]
            selected.extend(random.sample(available_overdue, min(overdue_count, len(available_overdue))))
            
            # Fill remaining slots with best-scored numbers
            while len(selected) < 6:
                all_scores = self.scorer.get_all_scores()
                available = [n for n in all_scores.keys() if n not in selected]
                if not available:
                    break
                
                # Pick from top scoring available numbers
                top_available = sorted([(n, s) for n, s in all_scores.items() if n in available],
                                     key=lambda x: x[1], reverse=True)
                selected.append(top_available[0][0])
            
            combination = sorted(selected[:6])
            
            # Validate with pattern validator
            is_valid, reason = PatternValidator.is_valid_combination(combination)
            if is_valid:
                return combination
        
        # If no valid combination found, return least problematic one
        return self._generate_random_valid_combination()
    
    def generate_pattern_based_combination(self) -> List[int]:
        """
        Generate combination that includes common pairs/triplets.
        Automatically excludes unrealistic patterns.
        """
        max_attempts = 100
        
        for attempt in range(max_attempts):
            selected = []
            
            # Start with a common pair
            if self.common_pairs:
                pair = random.choice(self.common_pairs[:10])
                selected.extend(pair)
            
            # Try to add numbers that form triplets with existing
            triplets = self.patterns['common_triplets']
            for triplet, info in triplets.items():
                if len(selected) >= 6:
                    break
                # Check if this triplet includes our pair
                if all(n in triplet for n in selected[:2]):
                    for num in triplet:
                        if num not in selected:
                            selected.append(num)
                            break
            
            # Fill remaining with scored numbers
            while len(selected) < 6:
                scores = self.scorer.get_all_scores()
                available = [n for n in scores.keys() if n not in selected]
                if not available:
                    break
                
                top_available = sorted([(n, s) for n, s in scores.items() if n in available],
                                     key=lambda x: x[1], reverse=True)
                selected.append(top_available[0][0])
            
            combination = sorted(selected[:6])
            
            # Validate with pattern validator
            is_valid, reason = PatternValidator.is_valid_combination(combination)
            if is_valid:
                return combination
        
        # Fallback
        return self._generate_random_valid_combination()
    
    def generate_statistical_mean_combination(self) -> List[int]:
        """
        Generate combination targeting historical mean sum.
        Automatically excludes unrealistic patterns.
        """
        target_sum = self.sum_mean
        tolerance = self.sum_std * 0.5
        
        max_attempts = 1000
        best_combo = None
        best_diff = float('inf')
        
        scores = self.scorer.get_all_scores()
        top_numbers = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:20]
        candidate_pool = [n for n, _ in top_numbers]
        
        for _ in range(max_attempts):
            combo = sorted(random.sample(candidate_pool, 6))
            
            # Validate pattern first
            is_valid, reason = PatternValidator.is_valid_combination(combo)
            if not is_valid:
                continue
            
            combo_sum = sum(combo)
            diff = abs(combo_sum - target_sum)
            
            if diff <= tolerance:
                return combo
            
            if diff < best_diff:
                best_diff = diff
                best_combo = combo
        
        # If no valid found, generate random valid
        if best_combo is None:
            return self._generate_random_valid_combination()
        
        return best_combo
    
    def generate_optimized_combination(self, 
                                      target_odd_even: str = "3:3",
                                      target_high_low: str = "3:3") -> List[int]:
        """
        Generate combination with specific distribution targets.
        Automatically excludes unrealistic patterns.
        
        Args:
            target_odd_even: Target ratio like "3:3" or "2:4"
            target_high_low: Target ratio like "3:3" or "4:2"
        
        Returns:
            List of 6 numbers meeting targets (validated)
        """
        odd_target, even_target = map(int, target_odd_even.split(':'))
        high_target, low_target = map(int, target_high_low.split(':'))
        
        scores = self.scorer.get_all_scores()
        
        # Separate by categories
        odds = [n for n in scores.keys() if n % 2 == 1]
        evens = [n for n in scores.keys() if n % 2 == 0]
        highs = [n for n in scores.keys() if n > LOTTO_CONFIG['high_low_threshold']]
        lows = [n for n in scores.keys() if n <= LOTTO_CONFIG['high_low_threshold']]
        
        # Sort by score
        odds.sort(key=lambda n: scores[n], reverse=True)
        evens.sort(key=lambda n: scores[n], reverse=True)
        highs.sort(key=lambda n: scores[n], reverse=True)
        lows.sort(key=lambda n: scores[n], reverse=True)
        
        max_attempts = 200
        for _ in range(max_attempts):
            selected = []
            
            # Select odds and evens
            odd_candidates = [n for n in odds if n not in selected]
            even_candidates = [n for n in evens if n not in selected]
            
            selected.extend(random.sample(odd_candidates[:15], min(odd_target, len(odd_candidates[:15]))))
            selected.extend(random.sample(even_candidates[:15], min(even_target, len(even_candidates[:15]))))
            
            # Verify high/low distribution
            dist = self.validator.check_distribution(selected)
            if dist['high'] == high_target and dist['low'] == low_target:
                combination = sorted(selected)
                
                # Validate pattern
                is_valid, reason = PatternValidator.is_valid_combination(combination)
                if is_valid:
                    return combination
        
        # If perfect match not found, return random valid
        return self._generate_random_valid_combination()
    
    def generate_multiple_combinations(self, 
                                      count: int = 5,
                                      strategies: List[str] = None) -> List[Dict]:
        """
        Generate multiple combinations using different strategies.
        
        Args:
            count: Number of combinations to generate
            strategies: List of strategy names or None for mixed
        
        Returns:
            List of dicts with combination and metadata
        """
        if strategies is None:
            strategies = ['balanced', 'pattern', 'statistical', 'optimized']
        
        combinations = []
        
        for i in range(count):
            strategy = strategies[i % len(strategies)]
            
            if strategy == 'balanced':
                combo = self.generate_balanced_combination()
                strategy_name = "Balanced (Hot/Cold/Overdue)"
            elif strategy == 'pattern':
                combo = self.generate_pattern_based_combination()
                strategy_name = "Pattern-Based (Common Pairs/Triplets)"
            elif strategy == 'statistical':
                combo = self.generate_statistical_mean_combination()
                strategy_name = "Statistical Mean Target"
            else:  # optimized
                combo = self.generate_optimized_combination()
                strategy_name = "Optimized Distribution"
            
            # Validate combination
            is_valid, reasons = self.validator.is_valid_combination(
                combo, self.sum_mean, self.sum_std,
                max_consecutive=EXCLUSION_RULES['max_consecutive'],
                stddev_multiplier=EXCLUSION_RULES['stddev_multiplier']
            )
            
            # Additional pattern validation
            pattern_valid, pattern_reason = PatternValidator.is_valid_combination(combo)
            if not pattern_valid:
                is_valid = False
                reasons.append(pattern_reason)
            
            # Calculate confidence score
            confidence = self._calculate_confidence(combo)
            
            # Calculate pattern diversity score
            diversity_score = PatternValidator.calculate_pattern_diversity_score(combo)
            
            # Generate lucky number
            lucky = random.randint(1, 6)
            
            combinations.append({
                'numbers': combo,
                'lucky_number': lucky,
                'strategy': strategy_name,
                'is_valid': is_valid,
                'validation_issues': reasons,
                'confidence_score': confidence,
                'diversity_score': diversity_score,
                'sum': sum(combo),
                'distribution': self.validator.check_distribution(combo)
            })
        
        return combinations
    
    def _calculate_confidence(self, combination: List[int]) -> float:
        """Calculate confidence score for a combination (0-100)."""
        scores = self.scorer.get_all_scores()
        
        # Average score of numbers in combination
        avg_score = np.mean([scores[n] for n in combination])
        
        # Check if includes common pairs
        pair_bonus = 0
        for pair in combinations(combination, 2):
            if pair in self.common_pairs:
                pair_bonus += 5
        
        # Distribution quality
        dist = self.validator.check_distribution(combination)
        dist_score = 0
        if dist['odd'] in [2, 3, 4] and dist['even'] in [2, 3, 4]:
            dist_score += 10
        if dist['high'] in [2, 3, 4] and dist['low'] in [2, 3, 4]:
            dist_score += 10
        
        # Sum proximity to mean
        sum_diff = abs(sum(combination) - self.sum_mean)
        sum_score = max(0, 20 - (sum_diff / self.sum_std) * 5)
        
        # Pattern diversity bonus (using new validator)
        diversity_score = PatternValidator.calculate_pattern_diversity_score(combination)
        diversity_bonus = (diversity_score / 100.0) * 10  # Up to 10 bonus points
        
        total = min(100, avg_score * 0.5 + pair_bonus + dist_score + sum_score + diversity_bonus)
        return round(total, 2)
    
    def _generate_random_valid_combination(self) -> List[int]:
        """
        Generate a random combination that passes pattern validation.
        Fallback method when other generators fail.
        """
        max_attempts = 1000
        all_numbers = list(range(1, 43))
        
        for _ in range(max_attempts):
            combo = sorted(random.sample(all_numbers, 6))
            is_valid, reason = PatternValidator.is_valid_combination(combo)
            if is_valid:
                return combo
        
        # Ultimate fallback - should rarely happen
        return [3, 11, 19, 27, 33, 40]


def create_wheel_system(numbers: List[int], guarantee: str = "3/6") -> List[List[int]]:
    """
    Create a wheel system covering multiple combinations.
    
    Args:
        numbers: Pool of numbers to wheel (typically 8-12 numbers)
        guarantee: Guarantee level like "3/6" (if 3 match, win something)
    
    Returns:
        List of 6-number combinations
    """
    if len(numbers) < 6:
        raise ValueError("Need at least 6 numbers for wheeling")
    
    # Full wheel: all possible combinations
    if len(numbers) <= 8:
        return [list(combo) for combo in combinations(numbers, 6)]
    
    # Abbreviated wheel for larger pools
    # This is a simplified version - professional wheels are more complex
    combos = []
    for _ in range(min(10, len(list(combinations(numbers, 6))))):
        combo = sorted(random.sample(numbers, 6))
        if combo not in combos:
            combos.append(combo)
    
    return combos


if __name__ == "__main__":
    # Test combination generator
    from scraper import SwissLottoScraper
    
    scraper = SwissLottoScraper()
    sample_draws = scraper.generate_sample_data(200)
    
    generator = CombinationGenerator(sample_draws)
    
    print("=== Combination Generation ===\n")
    
    combos = generator.generate_multiple_combinations(count=5)
    
    for i, combo_data in enumerate(combos, 1):
        print(f"Combination {i}: {combo_data['numbers']} + Lucky: {combo_data['lucky_number']}")
        print(f"  Strategy: {combo_data['strategy']}")
        print(f"  Sum: {combo_data['sum']}")
        print(f"  Distribution: Odd/Even {combo_data['distribution']['odd']}:{combo_data['distribution']['even']}, "
              f"High/Low {combo_data['distribution']['high']}:{combo_data['distribution']['low']}")
        print(f"  Confidence: {combo_data['confidence_score']}%")
        print(f"  Valid: {combo_data['is_valid']}")
        if not combo_data['is_valid']:
            print(f"  Issues: {', '.join(combo_data['validation_issues'])}")
        print()
    
    print("\n=== Wheel System Example ===")
    top_numbers = [n for n, _ in generator.scorer.get_top_numbers(10)]
    wheel = create_wheel_system(top_numbers[:8])
    print(f"Wheeling top 8 numbers: {top_numbers[:8]}")
    print(f"Generated {len(wheel)} combinations")
    for i, combo in enumerate(wheel[:5], 1):
        print(f"  {i}. {combo}")
