"""Pattern detection algorithms for Swiss Lotto draws."""

from collections import Counter, defaultdict
from typing import List, Dict, Tuple, Set
from itertools import combinations
import numpy as np


class PatternDetector:
    """Detect patterns in Swiss Lotto draw history."""
    
    def __init__(self, draws_data: List[Dict]):
        """
        Initialize with historical draw data.
        
        Args:
            draws_data: List of dicts with 'date', 'numbers', 'lucky_number'
        """
        self.draws = draws_data
        self.all_numbers_drawn = self._extract_all_numbers()
    
    def _extract_all_numbers(self) -> List[List[int]]:
        """Extract number lists from draws."""
        numbers_lists = []
        for draw in self.draws:
            if isinstance(draw['numbers'], list):
                numbers_lists.append(draw['numbers'])
            else:
                numbers_lists.append([int(n) for n in draw['numbers'].split(',')])
        return numbers_lists
    
    def find_consecutive_pairs(self) -> Dict[Tuple[int, int], int]:
        """
        Find consecutive number pairs (e.g., 11-12, 21-22).
        
        Returns:
            Dict mapping consecutive pair to frequency
        """
        consecutive_pairs = Counter()
        
        for numbers in self.all_numbers_drawn:
            sorted_nums = sorted(numbers)
            for i in range(len(sorted_nums) - 1):
                if sorted_nums[i+1] - sorted_nums[i] == 1:
                    pair = (sorted_nums[i], sorted_nums[i+1])
                    consecutive_pairs[pair] += 1
        
        return dict(consecutive_pairs.most_common())
    
    def find_common_pairs(self, min_frequency: int = 3) -> Dict[Tuple[int, int], Dict]:
        """
        Find most common number pairs (any combination).
        
        Args:
            min_frequency: Minimum times pair must appear
        
        Returns:
            Dict with pair info including frequency and last appearance
        """
        pair_counter = Counter()
        pair_last_seen = {}
        
        for idx, numbers in enumerate(self.all_numbers_drawn):
            # Generate all pairs from this draw
            for pair in combinations(sorted(numbers), 2):
                pair_counter[pair] += 1
                pair_last_seen[pair] = self.draws[idx]['date']
        
        # Filter by minimum frequency
        common_pairs = {
            pair: {
                'frequency': count,
                'last_seen': pair_last_seen[pair],
                'is_consecutive': (pair[1] - pair[0] == 1)
            }
            for pair, count in pair_counter.items()
            if count >= min_frequency
        }
        
        # Sort by frequency
        return dict(sorted(common_pairs.items(), 
                          key=lambda x: x[1]['frequency'], 
                          reverse=True))
    
    def find_common_triplets(self, min_frequency: int = 2) -> Dict[Tuple[int, int, int], Dict]:
        """
        Find most common number triplets.
        
        Args:
            min_frequency: Minimum times triplet must appear
        
        Returns:
            Dict with triplet info
        """
        triplet_counter = Counter()
        triplet_last_seen = {}
        
        for idx, numbers in enumerate(self.all_numbers_drawn):
            for triplet in combinations(sorted(numbers), 3):
                triplet_counter[triplet] += 1
                triplet_last_seen[triplet] = self.draws[idx]['date']
        
        common_triplets = {
            triplet: {
                'frequency': count,
                'last_seen': triplet_last_seen[triplet]
            }
            for triplet, count in triplet_counter.items()
            if count >= min_frequency
        }
        
        return dict(sorted(common_triplets.items(), 
                          key=lambda x: x[1]['frequency'], 
                          reverse=True))
    
    def find_common_quadruplets(self, min_frequency: int = 2) -> Dict[Tuple[int, int, int, int], Dict]:
        """Find most common number quadruplets."""
        quad_counter = Counter()
        quad_last_seen = {}
        
        for idx, numbers in enumerate(self.all_numbers_drawn):
            for quad in combinations(sorted(numbers), 4):
                quad_counter[quad] += 1
                quad_last_seen[quad] = self.draws[idx]['date']
        
        common_quads = {
            quad: {
                'frequency': count,
                'last_seen': quad_last_seen[quad]
            }
            for quad, count in quad_counter.items()
            if count >= min_frequency
        }
        
        return dict(sorted(common_quads.items(), 
                          key=lambda x: x[1]['frequency'], 
                          reverse=True))
    
    def analyze_clustering(self) -> Dict[str, float]:
        """
        Analyze number clustering (proximity of numbers).
        
        Returns:
            Statistics about number clustering patterns
        """
        gaps = []
        
        for numbers in self.all_numbers_drawn:
            sorted_nums = sorted(numbers)
            # Calculate gaps between consecutive numbers
            for i in range(len(sorted_nums) - 1):
                gaps.append(sorted_nums[i+1] - sorted_nums[i])
        
        return {
            'mean_gap': np.mean(gaps),
            'median_gap': np.median(gaps),
            'std_gap': np.std(gaps),
            'min_gap': np.min(gaps),
            'max_gap': np.max(gaps)
        }
    
    def detect_decade_patterns(self) -> Dict[str, int]:
        """
        Analyze distribution across decades (1-10, 11-20, 21-30, 31-40, 41-42).
        
        Returns:
            Count of how numbers are distributed across decades
        """
        decade_distribution = defaultdict(lambda: defaultdict(int))
        
        for numbers in self.all_numbers_drawn:
            decade_count = defaultdict(int)
            for num in numbers:
                decade = ((num - 1) // 10) * 10 + 1  # 1, 11, 21, 31, 41
                decade_count[f"{decade}-{min(decade+9, 42)}"] += 1
            
            # Track how many numbers from each decade
            for decade, count in decade_count.items():
                decade_distribution[decade][count] += 1
        
        return dict(decade_distribution)
    
    def find_number_associations(self, target_number: int, top_n: int = 5) -> List[Tuple[int, int]]:
        """
        Find numbers that most frequently appear with a target number.
        
        Args:
            target_number: The number to analyze
            top_n: How many associated numbers to return
        
        Returns:
            List of (number, frequency) tuples
        """
        associations = Counter()
        
        for numbers in self.all_numbers_drawn:
            if target_number in numbers:
                for num in numbers:
                    if num != target_number:
                        associations[num] += 1
        
        return associations.most_common(top_n)
    
    def get_all_patterns(self) -> Dict:
        """Get comprehensive pattern analysis."""
        return {
            'consecutive_pairs': self.find_consecutive_pairs(),
            'common_pairs': dict(list(self.find_common_pairs().items())[:20]),
            'common_triplets': dict(list(self.find_common_triplets().items())[:15]),
            'common_quadruplets': dict(list(self.find_common_quadruplets().items())[:10]),
            'clustering': self.analyze_clustering(),
            'decade_patterns': self.detect_decade_patterns()
        }


class CombinationValidator:
    """Validate number combinations against historical patterns."""
    
    def __init__(self, draws_data: List[Dict]):
        self.draws = draws_data
        self.winning_combinations = self._extract_winning_combos()
    
    def _extract_winning_combos(self) -> Set[Tuple[int, ...]]:
        """Extract all historical winning combinations."""
        combos = set()
        for draw in self.draws:
            if isinstance(draw['numbers'], list):
                combo = tuple(sorted(draw['numbers']))
            else:
                combo = tuple(sorted([int(n) for n in draw['numbers'].split(',')]))
            combos.add(combo)
        return combos
    
    def has_won_before(self, numbers: List[int]) -> bool:
        """Check if this exact combination has won before."""
        combo = tuple(sorted(numbers))
        return combo in self.winning_combinations
    
    def count_consecutive(self, numbers: List[int]) -> int:
        """Count consecutive numbers in combination."""
        sorted_nums = sorted(numbers)
        consecutive = 0
        
        for i in range(len(sorted_nums) - 1):
            if sorted_nums[i+1] - sorted_nums[i] == 1:
                consecutive += 1
        
        return consecutive
    
    def check_distribution(self, numbers: List[int]) -> Dict[str, int]:
        """Check odd/even and high/low distribution."""
        odd_count = sum(1 for n in numbers if n % 2 == 1)
        even_count = len(numbers) - odd_count
        high_count = sum(1 for n in numbers if n > 21)
        low_count = len(numbers) - high_count
        
        return {
            'odd': odd_count,
            'even': even_count,
            'high': high_count,
            'low': low_count
        }
    
    def check_decade_concentration(self, numbers: List[int]) -> Dict[str, int]:
        """Check if numbers are concentrated in single decade."""
        decade_count = defaultdict(int)
        
        for num in numbers:
            decade = ((num - 1) // 10) * 10 + 1
            decade_count[f"{decade}-{min(decade+9, 42)}"] += 1
        
        return dict(decade_count)
    
    def is_valid_combination(self, numbers: List[int], 
                            sum_mean: float, 
                            sum_std: float,
                            max_consecutive: int = 3,
                            stddev_multiplier: float = 2.0) -> Tuple[bool, List[str]]:
        """
        Validate combination against all exclusion rules.
        
        Returns:
            Tuple of (is_valid, list_of_reasons_if_invalid)
        """
        reasons = []
        
        # Check if already won
        if self.has_won_before(numbers):
            reasons.append("This exact combination has already won")
        
        # Check consecutive numbers
        consecutive = self.count_consecutive(numbers)
        if consecutive >= max_consecutive:
            reasons.append(f"Too many consecutive numbers ({consecutive})")
        
        # Check distribution
        dist = self.check_distribution(numbers)
        if dist['odd'] == 0 or dist['even'] == 0:
            reasons.append(f"Extreme odd/even ratio ({dist['odd']}:{dist['even']})")
        if dist['high'] == 0 or dist['low'] == 0:
            reasons.append(f"Extreme high/low ratio ({dist['high']}:{dist['low']})")
        
        # Check sum
        total_sum = sum(numbers)
        if abs(total_sum - sum_mean) > (stddev_multiplier * sum_std):
            reasons.append(f"Sum {total_sum} is outside acceptable range")
        
        # Check decade concentration
        decades = self.check_decade_concentration(numbers)
        if any(count >= 5 for count in decades.values()):
            reasons.append("Too many numbers from same decade")
        
        return (len(reasons) == 0, reasons)


if __name__ == "__main__":
    # Test pattern detection
    from scraper import SwissLottoScraper
    
    scraper = SwissLottoScraper()
    sample_draws = scraper.generate_sample_data(100)
    
    detector = PatternDetector(sample_draws)
    
    print("=== Pattern Analysis ===")
    patterns = detector.get_all_patterns()
    
    print("\nTop 10 Consecutive Pairs:")
    for pair, freq in list(patterns['consecutive_pairs'].items())[:10]:
        print(f"  {pair[0]}-{pair[1]}: {freq} times")
    
    print("\nTop 10 Common Pairs:")
    for pair, info in list(patterns['common_pairs'].items())[:10]:
        print(f"  {pair[0]}-{pair[1]}: {info['frequency']} times (consecutive: {info['is_consecutive']})")
    
    print("\nTop 5 Common Triplets:")
    for triplet, info in list(patterns['common_triplets'].items())[:5]:
        print(f"  {triplet}: {info['frequency']} times")
    
    print("\nClustering Statistics:")
    for key, value in patterns['clustering'].items():
        print(f"  {key}: {value:.2f}")
    
    print("\n=== Combination Validation ===")
    validator = CombinationValidator(sample_draws)
    
    test_combo = [1, 2, 3, 4, 5, 6]  # Obviously bad combination
    is_valid, reasons = validator.is_valid_combination(test_combo, 126, 20)
    print(f"\nTest combination {test_combo}:")
    print(f"Valid: {is_valid}")
    if not is_valid:
        print("Reasons:")
        for reason in reasons:
            print(f"  - {reason}")
