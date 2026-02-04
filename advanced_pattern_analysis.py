"""
Advanced Mathematical Pattern Analysis for Swiss Lotto
Using Benford's Law, Fibonacci Sequences, and Statistical Anomaly Detection
"""

import pandas as pd
import numpy as np
from scipy import stats
from collections import Counter
import math
from typing import List, Dict, Tuple

class BenfordAnalyzer:
    """
    Analyze lottery numbers using Benford's Law
    Benford's Law states that in many naturally occurring datasets,
    the leading digit is more likely to be small (1 appears ~30% of the time)
    """
    
    # Expected distribution according to Benford's Law
    BENFORD_EXPECTED = {
        1: 0.301, 2: 0.176, 3: 0.125, 4: 0.097, 5: 0.079,
        6: 0.067, 7: 0.058, 8: 0.051, 9: 0.046
    }
    
    @staticmethod
    def get_first_digit(number: int) -> int:
        """Extract first digit of a number"""
        return int(str(abs(number))[0])
    
    @staticmethod
    def analyze_first_digits(numbers: List[int]) -> Dict:
        """Analyze first digit distribution and compare to Benford's Law"""
        first_digits = [BenfordAnalyzer.get_first_digit(n) for n in numbers if n > 0]
        total = len(first_digits)
        
        observed = Counter(first_digits)
        observed_dist = {d: observed.get(d, 0) / total for d in range(1, 10)}
        
        # Calculate Chi-square goodness of fit test
        chi_square = 0
        deviations = {}
        
        for digit in range(1, 10):
            expected_count = BenfordAnalyzer.BENFORD_EXPECTED[digit] * total
            observed_count = observed.get(digit, 0)
            
            if expected_count > 0:
                chi_square += ((observed_count - expected_count) ** 2) / expected_count
                deviations[digit] = observed_count - expected_count
        
        # Degrees of freedom = 9 - 1 = 8
        p_value = 1 - stats.chi2.cdf(chi_square, 8)
        
        return {
            'observed_distribution': observed_dist,
            'expected_distribution': BenfordAnalyzer.BENFORD_EXPECTED,
            'chi_square_statistic': chi_square,
            'p_value': p_value,
            'follows_benford': p_value > 0.05,  # If p > 0.05, follows Benford's Law
            'deviations': deviations
        }
    
    @staticmethod
    def identify_anomalies(numbers: List[int], threshold: float = 2.0) -> List[int]:
        """
        Identify numbers that deviate significantly from Benford's Law
        These might be more or less likely to appear in a truly random lottery
        """
        result = BenfordAnalyzer.analyze_first_digits(numbers)
        deviations = result['deviations']
        
        # Calculate standard deviation of deviations
        std_dev = np.std(list(deviations.values()))
        mean_dev = np.mean(list(deviations.values()))
        
        anomalies = []
        for digit, deviation in deviations.items():
            z_score = (deviation - mean_dev) / std_dev if std_dev > 0 else 0
            if abs(z_score) > threshold:
                anomalies.append(digit)
        
        return anomalies


class FibonacciAnalyzer:
    """
    Analyze patterns using Fibonacci sequences
    Fibonacci numbers appear in natural systems and can reveal underlying patterns
    """
    
    @staticmethod
    def generate_fibonacci(max_value: int) -> List[int]:
        """Generate Fibonacci numbers up to max_value"""
        fib = [1, 1]
        while fib[-1] + fib[-2] <= max_value:
            fib.append(fib[-1] + fib[-2])
        return fib
    
    @staticmethod
    def is_fibonacci_number(n: int) -> bool:
        """Check if a number is a Fibonacci number"""
        # A number is Fibonacci if one of (5*n^2 + 4) or (5*n^2 - 4) is a perfect square
        return (
            FibonacciAnalyzer._is_perfect_square(5 * n * n + 4) or
            FibonacciAnalyzer._is_perfect_square(5 * n * n - 4)
        )
    
    @staticmethod
    def _is_perfect_square(n: int) -> bool:
        """Check if a number is a perfect square"""
        root = int(math.sqrt(n))
        return root * root == n
    
    @staticmethod
    def analyze_fibonacci_presence(numbers: List[int], max_number: int = 42) -> Dict:
        """Analyze how often Fibonacci numbers appear in the dataset"""
        fib_numbers = set(FibonacciAnalyzer.generate_fibonacci(max_number))
        
        total_draws = len(numbers)
        fib_appearances = sum(1 for n in numbers if n in fib_numbers)
        
        # Expected frequency if random
        fib_count_in_range = len([f for f in fib_numbers if f <= max_number])
        expected_frequency = fib_count_in_range / max_number
        actual_frequency = fib_appearances / total_draws if total_draws > 0 else 0
        
        return {
            'fibonacci_numbers': sorted(fib_numbers),
            'total_appearances': fib_appearances,
            'actual_frequency': actual_frequency,
            'expected_frequency': expected_frequency,
            'overrepresented': actual_frequency > expected_frequency * 1.2,
            'ratio': actual_frequency / expected_frequency if expected_frequency > 0 else 0
        }
    
    @staticmethod
    def find_fibonacci_ratios(numbers: List[int]) -> List[Tuple[int, int, float]]:
        """
        Find pairs of numbers that approximate the golden ratio (phi ≈ 1.618)
        This is the limit of consecutive Fibonacci ratios
        """
        phi = (1 + math.sqrt(5)) / 2
        ratios = []
        
        for i, n1 in enumerate(numbers):
            for n2 in numbers[i+1:]:
                if n1 > 0 and n2 > n1:
                    ratio = n2 / n1
                    # Check if close to phi (within 10%)
                    if abs(ratio - phi) < phi * 0.1:
                        ratios.append((n1, n2, ratio))
        
        return sorted(ratios, key=lambda x: abs(x[2] - phi))


class AnomalyDetector:
    """
    Detect statistical anomalies that might indicate non-random patterns
    """
    
    @staticmethod
    def detect_clustering(numbers: List[int], window: int = 5) -> Dict:
        """
        Detect if numbers tend to cluster (appear close together)
        Uses spatial autocorrelation
        """
        if len(numbers) < 2:
            return {'clustered': False, 'score': 0}
        
        sorted_nums = sorted(numbers)
        gaps = [sorted_nums[i+1] - sorted_nums[i] for i in range(len(sorted_nums)-1)]
        
        mean_gap = np.mean(gaps)
        std_gap = np.std(gaps)
        
        # Count gaps smaller than expected
        small_gaps = sum(1 for g in gaps if g < mean_gap - std_gap)
        
        clustering_score = small_gaps / len(gaps) if gaps else 0
        
        return {
            'mean_gap': mean_gap,
            'std_gap': std_gap,
            'clustering_score': clustering_score,
            'clustered': clustering_score > 0.3
        }
    
    @staticmethod
    def detect_periodicity(sequence: List[int]) -> Dict:
        """
        Detect periodic patterns using autocorrelation
        """
        if len(sequence) < 10:
            return {'periodic': False, 'period': None}
        
        # Calculate autocorrelation
        normalized = (sequence - np.mean(sequence)) / np.std(sequence)
        autocorr = np.correlate(normalized, normalized, mode='full')
        autocorr = autocorr[len(autocorr)//2:]
        autocorr = autocorr / autocorr[0]  # Normalize
        
        # Find peaks in autocorrelation (excluding lag 0)
        peaks = []
        for i in range(1, min(len(autocorr), len(sequence)//2)):
            if i > 0 and i < len(autocorr) - 1:
                if autocorr[i] > autocorr[i-1] and autocorr[i] > autocorr[i+1]:
                    if autocorr[i] > 0.3:  # Significant correlation
                        peaks.append((i, autocorr[i]))
        
        if peaks:
            best_period = max(peaks, key=lambda x: x[1])
            return {
                'periodic': True,
                'period': best_period[0],
                'correlation': best_period[1],
                'all_periods': peaks
            }
        
        return {'periodic': False, 'period': None}
    
    @staticmethod
    def detect_repeating_patterns(draw_history: List[List[int]], min_frequency: int = 3) -> List[Dict]:
        """
        Detect number combinations that repeat more than expected by chance
        """
        # Look for pairs and triplets
        patterns = []
        
        # Check all pairs
        pair_counter = Counter()
        for draw in draw_history:
            for i, n1 in enumerate(draw):
                for n2 in draw[i+1:]:
                    pair = tuple(sorted([n1, n2]))
                    pair_counter[pair] += 1
        
        # Find significantly frequent pairs
        total_draws = len(draw_history)
        expected_pair_freq = total_draws * 0.02  # Rough estimate
        
        for pair, count in pair_counter.most_common(20):
            if count >= min_frequency and count > expected_pair_freq * 1.5:
                patterns.append({
                    'type': 'pair',
                    'numbers': list(pair),
                    'frequency': count,
                    'percentage': (count / total_draws) * 100
                })
        
        return patterns


class AdvancedPatternAnalyzer:
    """
    Main analyzer combining all mathematical approaches
    """
    
    def __init__(self, csv_path: str):
        """Load historical draw data"""
        self.df = pd.read_csv(csv_path)
        self.df['Date'] = pd.to_datetime(self.df['Date'])
        self.df = self.df.sort_values('Date', ascending=False)
        
        # Extract all main numbers
        self.all_numbers = []
        for _, row in self.df.iterrows():
            self.all_numbers.extend([row['N1'], row['N2'], row['N3'], 
                                    row['N4'], row['N5'], row['N6']])
    
    def full_analysis(self) -> Dict:
        """Perform comprehensive pattern analysis"""
        print("\n" + "="*70)
        print("ADVANCED MATHEMATICAL PATTERN ANALYSIS")
        print("="*70)
        
        results = {}
        
        # 1. Benford's Law Analysis
        print("\n📊 BENFORD'S LAW ANALYSIS")
        print("-" * 70)
        benford = BenfordAnalyzer.analyze_first_digits(self.all_numbers)
        results['benford'] = benford
        
        print(f"Chi-square statistic: {benford['chi_square_statistic']:.4f}")
        print(f"P-value: {benford['p_value']:.6f}")
        print(f"Follows Benford's Law: {'YES ✓' if benford['follows_benford'] else 'NO ✗'}")
        
        if not benford['follows_benford']:
            print("\n⚠️  LOTTERY NUMBERS DO NOT FOLLOW BENFORD'S LAW")
            print("   This is EXPECTED for lottery numbers (1-42 range)")
            print("   True fraud detection would show Benford conformance in manipulated data")
        
        print("\nFirst Digit Distribution Comparison:")
        for digit in range(1, 10):
            obs = benford['observed_distribution'].get(digit, 0)
            exp = benford['expected_distribution'][digit]
            diff = obs - exp
            bar_obs = '█' * int(obs * 100)
            bar_exp = '░' * int(exp * 100)
            print(f"  {digit}: Observed {obs:.3f} {bar_obs}")
            print(f"     Expected {exp:.3f} {bar_exp} | Diff: {diff:+.3f}")
        
        # Identify anomalous first digits
        anomalies = BenfordAnalyzer.identify_anomalies(self.all_numbers)
        if anomalies:
            print(f"\n🔍 Anomalous first digits (statistical outliers): {anomalies}")
            print("   → Numbers starting with these digits may be under/over-represented")
        
        # 2. Fibonacci Analysis
        print("\n\n🌀 FIBONACCI SEQUENCE ANALYSIS")
        print("-" * 70)
        fib_analysis = FibonacciAnalyzer.analyze_fibonacci_presence(self.all_numbers, max_number=42)
        results['fibonacci'] = fib_analysis
        
        print(f"Fibonacci numbers in range 1-42: {fib_analysis['fibonacci_numbers']}")
        print(f"Total appearances: {fib_analysis['total_appearances']}")
        print(f"Actual frequency: {fib_analysis['actual_frequency']:.4f}")
        print(f"Expected frequency: {fib_analysis['expected_frequency']:.4f}")
        print(f"Ratio (actual/expected): {fib_analysis['ratio']:.2f}x")
        
        if fib_analysis['overrepresented']:
            print("\n✨ Fibonacci numbers are OVERREPRESENTED!")
            print("   → Consider including more Fibonacci numbers in selections")
        else:
            print("\n→ Fibonacci numbers appear at normal frequency")
        
        # Golden ratio pairs
        print("\n🔱 Golden Ratio Pairs (φ ≈ 1.618):")
        golden_pairs = FibonacciAnalyzer.find_fibonacci_ratios(list(range(1, 43)))[:10]
        for n1, n2, ratio in golden_pairs:
            print(f"   {n1:2d} : {n2:2d} = {ratio:.3f} (error: {abs(ratio - 1.618):.3f})")
        
        results['golden_pairs'] = golden_pairs
        
        # 3. Anomaly Detection
        print("\n\n🎯 STATISTICAL ANOMALY DETECTION")
        print("-" * 70)
        
        # Clustering analysis
        clustering = AnomalyDetector.detect_clustering(self.all_numbers)
        results['clustering'] = clustering
        
        print(f"Mean gap between numbers: {clustering['mean_gap']:.2f}")
        print(f"Clustering score: {clustering['clustering_score']:.2f}")
        print(f"Numbers show clustering: {'YES - numbers tend to appear close together' if clustering['clustered'] else 'NO'}")
        
        # Periodicity detection
        print("\n⏱️  Periodicity Analysis:")
        number_frequency = self.df[['N1', 'N2', 'N3', 'N4', 'N5', 'N6']].values.flatten()
        periodicity = AnomalyDetector.detect_periodicity(number_frequency)
        results['periodicity'] = periodicity
        
        if periodicity['periodic']:
            print(f"   ⚠️  PERIODIC PATTERN DETECTED!")
            print(f"   Period: {periodicity['period']} draws")
            print(f"   Correlation: {periodicity['correlation']:.3f}")
        else:
            print("   → No significant periodicity detected (expected for random lottery)")
        
        # Repeating patterns
        print("\n🔄 Repeating Number Combinations:")
        draw_history = self.df[['N1', 'N2', 'N3', 'N4', 'N5', 'N6']].values.tolist()
        patterns = AnomalyDetector.detect_repeating_patterns(draw_history, min_frequency=3)
        results['repeating_patterns'] = patterns
        
        if patterns:
            print(f"   Found {len(patterns)} significantly frequent pairs:")
            for pattern in patterns[:10]:
                print(f"   {pattern['numbers']} - appeared {pattern['frequency']} times ({pattern['percentage']:.1f}%)")
        else:
            print("   → No significantly repeating patterns found")
        
        return results
    
    def generate_optimized_numbers(self, results: Dict) -> List[int]:
        """
        Generate number selection based on pattern analysis
        """
        print("\n\n🎲 PATTERN-BASED NUMBER GENERATION")
        print("-" * 70)
        
        candidates = list(range(1, 43))
        scores = {n: 0 for n in candidates}
        
        # 1. Penalize numbers with anomalous first digits
        benford = results['benford']
        anomalous_digits = BenfordAnalyzer.identify_anomalies(self.all_numbers, threshold=1.5)
        for num in candidates:
            first_digit = BenfordAnalyzer.get_first_digit(num)
            if first_digit in anomalous_digits:
                scores[num] -= 10
        
        # 2. Boost Fibonacci numbers if overrepresented
        fib = results['fibonacci']
        if fib['overrepresented']:
            for num in fib['fibonacci_numbers']:
                if num in scores:
                    scores[num] += 15
        
        # 3. Consider golden ratio pairs
        for n1, n2, _ in results['golden_pairs'][:5]:
            scores[n1] += 5
            scores[n2] += 5
        
        # 4. Favor numbers from frequent pairs
        if results['repeating_patterns']:
            for pattern in results['repeating_patterns'][:5]:
                for num in pattern['numbers']:
                    scores[num] += 8
        
        # 5. Add randomness based on recent frequency
        recent_freq = Counter(self.all_numbers[-100:])  # Last 100 numbers
        for num, count in recent_freq.items():
            scores[num] += count * 2
        
        # Select top 6 numbers
        sorted_numbers = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        selected = [num for num, score in sorted_numbers[:6]]
        
        print("Selected numbers based on patterns:")
        print(f"  {sorted(selected)}")
        print("\nScoring breakdown (top 15):")
        for num, score in sorted_numbers[:15]:
            fib_mark = '🌀' if num in fib['fibonacci_numbers'] else '  '
            print(f"  {fib_mark} {num:2d}: {score:+4.0f} points")
        
        return sorted(selected)


def main():
    """Run advanced pattern analysis"""
    csv_path = 'data/historical_draws.csv'
    
    print("\n╔════════════════════════════════════════════════════════════════╗")
    print("║  ADVANCED PATTERN ANALYSIS FOR SWISS LOTTO                    ║")
    print("║  Using Benford's Law, Fibonacci, & Anomaly Detection          ║")
    print("╚════════════════════════════════════════════════════════════════╝")
    
    analyzer = AdvancedPatternAnalyzer(csv_path)
    results = analyzer.full_analysis()
    optimized_numbers = analyzer.generate_optimized_numbers(results)
    
    print("\n\n" + "="*70)
    print("FINAL RECOMMENDATIONS")
    print("="*70)
    print(f"\n✨ Pattern-optimized combination: {optimized_numbers}")
    print("\n⚠️  IMPORTANT DISCLAIMER:")
    print("   - These patterns are for educational/analytical purposes")
    print("   - Lottery draws are designed to be random")
    print("   - Past patterns DO NOT predict future outcomes")
    print("   - Mathematical analysis shows what HAS happened, not what WILL happen")
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    main()
