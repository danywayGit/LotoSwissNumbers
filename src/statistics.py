"""Statistical analysis engine for Swiss Lotto data."""

import numpy as np
import pandas as pd
from scipy import stats
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
from collections import Counter
import sys
sys.path.append('..')
from config import LOTTO_CONFIG, ANALYSIS_CONFIG, PROBABILITY_WEIGHTS


class LottoStatistics:
    """Core statistical analysis for Swiss Lotto draws."""
    
    def __init__(self, draws_data: List[Dict]):
        """
        Initialize with historical draw data.
        
        Args:
            draws_data: List of dicts with 'date', 'numbers', 'lucky_number'
        """
        self.draws = draws_data
        self.df = self._create_dataframe()
        self.all_numbers = range(1, LOTTO_CONFIG['main_numbers']['max'] + 1)
    
    def _create_dataframe(self) -> pd.DataFrame:
        """Convert draws data to pandas DataFrame."""
        records = []
        for draw in self.draws:
            numbers = draw['numbers'] if isinstance(draw['numbers'], list) else [int(n) for n in draw['numbers'].split(',')]
            records.append({
                'date': draw['date'],
                'numbers': numbers,
                'lucky_number': draw['lucky_number'],
                'sum': sum(numbers),
                'mean': np.mean(numbers),
                'std': np.std(numbers),
                'odd_count': sum(1 for n in numbers if n % 2 == 1),
                'even_count': sum(1 for n in numbers if n % 2 == 0),
                'high_count': sum(1 for n in numbers if n > LOTTO_CONFIG['high_low_threshold']),
                'low_count': sum(1 for n in numbers if n <= LOTTO_CONFIG['high_low_threshold']),
                'range': max(numbers) - min(numbers)
            })
        
        df = pd.DataFrame(records)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date', ascending=False).reset_index(drop=True)
        return df
    
    def calculate_frequency(self, recent_n: int = None) -> Dict[int, int]:
        """
        Calculate frequency of each number.
        
        Args:
            recent_n: If provided, only count last N draws
        
        Returns:
            Dict mapping number to frequency count
        """
        draws_to_analyze = self.df.head(recent_n) if recent_n else self.df
        
        frequency = Counter()
        for numbers_list in draws_to_analyze['numbers']:
            frequency.update(numbers_list)
        
        # Ensure all numbers are represented
        for num in self.all_numbers:
            if num not in frequency:
                frequency[num] = 0
        
        return dict(sorted(frequency.items()))
    
    def identify_hot_cold_numbers(self, recent_n: int = None) -> Tuple[List[int], List[int]]:
        """
        Identify hot and cold numbers based on frequency percentiles.
        
        Returns:
            Tuple of (hot_numbers, cold_numbers)
        """
        freq = self.calculate_frequency(recent_n)
        frequencies = list(freq.values())
        
        hot_threshold = np.percentile(frequencies, ANALYSIS_CONFIG['hot_threshold_percentile'])
        cold_threshold = np.percentile(frequencies, ANALYSIS_CONFIG['cold_threshold_percentile'])
        
        hot_numbers = [num for num, f in freq.items() if f >= hot_threshold]
        cold_numbers = [num for num, f in freq.items() if f <= cold_threshold]
        
        return hot_numbers, cold_numbers
    
    def calculate_overdue_numbers(self) -> Dict[int, int]:
        """
        Calculate how many draws each number has been absent.
        
        Returns:
            Dict mapping number to days overdue
        """
        overdue = {}
        today = datetime.now().date()
        
        for num in self.all_numbers:
            last_appearance = None
            
            for idx, row in self.df.iterrows():
                if num in row['numbers']:
                    last_appearance = row['date']
                    break
            
            if last_appearance:
                days_overdue = (today - last_appearance.date()).days
            else:
                # Never appeared - use full dataset range
                days_overdue = (today - self.df['date'].min().date()).days
            
            overdue[num] = days_overdue
        
        return dict(sorted(overdue.items(), key=lambda x: x[1], reverse=True))
    
    def calculate_average_interval(self, number: int) -> float:
        """Calculate average days between appearances of a number."""
        appearances = []
        
        for idx, row in self.df.iterrows():
            if number in row['numbers']:
                appearances.append(row['date'])
        
        if len(appearances) < 2:
            return 0.0
        
        # Calculate intervals between consecutive appearances
        intervals = [(appearances[i] - appearances[i+1]).days 
                    for i in range(len(appearances) - 1)]
        
        return np.mean(intervals) if intervals else 0.0
    
    def get_sum_statistics(self) -> Dict[str, float]:
        """Calculate statistics for the sum of drawn numbers."""
        return {
            'mean': self.df['sum'].mean(),
            'median': self.df['sum'].median(),
            'std': self.df['sum'].std(),
            'min': self.df['sum'].min(),
            'max': self.df['sum'].max(),
            'q1': self.df['sum'].quantile(0.25),
            'q3': self.df['sum'].quantile(0.75)
        }
    
    def get_distribution_patterns(self) -> Dict[str, Dict]:
        """Analyze odd/even and high/low distribution patterns."""
        
        # Odd/Even distribution
        odd_even_dist = self.df.groupby(['odd_count', 'even_count']).size()
        odd_even_pct = (odd_even_dist / len(self.df) * 100).to_dict()
        
        # High/Low distribution
        high_low_dist = self.df.groupby(['high_count', 'low_count']).size()
        high_low_pct = (high_low_dist / len(self.df) * 100).to_dict()
        
        return {
            'odd_even': {f"{o}:{e}": pct for (o, e), pct in odd_even_pct.items()},
            'high_low': {f"{h}:{l}": pct for (h, l), pct in high_low_pct.items()}
        }
    
    def calculate_root_sum(self, numbers: List[int]) -> int:
        """Calculate root sum (iterative digit sum until single digit)."""
        total = sum(numbers)
        while total >= 10:
            total = sum(int(d) for d in str(total))
        return total
    
    def get_comprehensive_stats(self) -> Dict:
        """Get all statistics in one call."""
        freq_all = self.calculate_frequency()
        freq_recent = self.calculate_frequency(ANALYSIS_CONFIG['recent_draws_count'])
        freq_short = self.calculate_frequency(ANALYSIS_CONFIG['short_term_draws'])
        hot, cold = self.identify_hot_cold_numbers(ANALYSIS_CONFIG['recent_draws_count'])
        overdue = self.calculate_overdue_numbers()
        sum_stats = self.get_sum_statistics()
        distributions = self.get_distribution_patterns()
        
        return {
            'frequency': {
                'all_time': freq_all,
                'recent_75': freq_recent,
                'recent_20': freq_short
            },
            'hot_numbers': hot,
            'cold_numbers': cold,
            'overdue': overdue,
            'sum_statistics': sum_stats,
            'distributions': distributions,
            'total_draws': len(self.df),
            'date_range': {
                'start': self.df['date'].min().strftime('%Y-%m-%d'),
                'end': self.df['date'].max().strftime('%Y-%m-%d')
            }
        }


class NumberScorer:
    """Calculate probability scores for numbers based on multiple factors."""
    
    def __init__(self, stats: LottoStatistics):
        self.stats = stats
        self.weights = PROBABILITY_WEIGHTS
    
    def score_number(self, number: int) -> float:
        """
        Calculate composite probability score for a number.
        
        Returns:
            Score between 0 and 100
        """
        comp_stats = self.stats.get_comprehensive_stats()
        
        # Frequency score (normalized)
        freq_all = comp_stats['frequency']['all_time'][number]
        max_freq = max(comp_stats['frequency']['all_time'].values())
        freq_score = (freq_all / max_freq) * 100 if max_freq > 0 else 0
        
        # Overdue score (inverted - more overdue = higher score)
        overdue_days = comp_stats['overdue'][number]
        max_overdue = max(comp_stats['overdue'].values())
        overdue_score = (overdue_days / max_overdue) * 100 if max_overdue > 0 else 0
        
        # Recent performance score
        freq_recent = comp_stats['frequency']['recent_75'][number]
        max_recent = max(comp_stats['frequency']['recent_75'].values())
        recent_score = (freq_recent / max_recent) * 100 if max_recent > 0 else 0
        
        # Composite score
        composite = (
            freq_score * self.weights['frequency'] +
            overdue_score * self.weights['overdue'] +
            recent_score * (self.weights['pair_triplet'] + self.weights['distribution'] + self.weights['statistical_norm'])
        )
        
        return composite
    
    def get_all_scores(self) -> Dict[int, float]:
        """Get scores for all numbers."""
        return {num: self.score_number(num) for num in range(1, 43)}
    
    def get_top_numbers(self, n: int = 12) -> List[Tuple[int, float]]:
        """Get top N numbers by score."""
        scores = self.get_all_scores()
        return sorted(scores.items(), key=lambda x: x[1], reverse=True)[:n]


if __name__ == "__main__":
    # Test with sample data
    from scraper import SwissLottoScraper
    
    scraper = SwissLottoScraper()
    sample_draws = scraper.generate_sample_data(100)
    
    stats = LottoStatistics(sample_draws)
    print("=== Comprehensive Statistics ===")
    comp_stats = stats.get_comprehensive_stats()
    
    print(f"\nTotal draws analyzed: {comp_stats['total_draws']}")
    print(f"Date range: {comp_stats['date_range']['start']} to {comp_stats['date_range']['end']}")
    
    print(f"\nHot numbers (top 10): {comp_stats['hot_numbers'][:10]}")
    print(f"Cold numbers (bottom 10): {comp_stats['cold_numbers'][:10]}")
    
    print(f"\nSum statistics:")
    for key, value in comp_stats['sum_statistics'].items():
        print(f"  {key}: {value:.2f}")
    
    print("\n=== Number Scoring ===")
    scorer = NumberScorer(stats)
    top_numbers = scorer.get_top_numbers(10)
    print("Top 10 numbers by composite score:")
    for num, score in top_numbers:
        print(f"  Number {num}: {score:.2f}")
