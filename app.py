"""Flask web dashboard for LotoSwissNumbers."""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import FLASK_CONFIG, DATABASE_PATH
from src.scraper import SwissLottoScraper, create_sample_csv
from src.statistics import LottoStatistics, NumberScorer
from src.patterns import PatternDetector
from src.generator import CombinationGenerator
import json
from datetime import datetime
import numpy as np

app = Flask(__name__)
CORS(app)

# Global data storage (in production, use database)
DRAWS_DATA = []


def convert_to_native(obj):
    """Convert NumPy types to native Python types for JSON serialization."""
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, dict):
        return {key: convert_to_native(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_to_native(item) for item in obj]
    elif isinstance(obj, tuple):
        return tuple(convert_to_native(item) for item in obj)
    return obj


def initialize_data():
    """Load or generate initial data."""
    global DRAWS_DATA
    
    # Check if we have a database or CSV
    csv_path = "data/historical_draws.csv"
    
    if os.path.exists(csv_path):
        print(f"Loading data from {csv_path}")
        scraper = SwissLottoScraper()
        DRAWS_DATA = scraper.parse_csv_file(csv_path)
    else:
        print("No data found. Generating historical data from 2016 to today...")
        os.makedirs("data", exist_ok=True)
        create_sample_csv(csv_path)  # No num_draws = generate all from 2016 to today
        scraper = SwissLottoScraper()
        DRAWS_DATA = scraper.parse_csv_file(csv_path)
    
    print(f"Loaded {len(DRAWS_DATA)} historical draws")
    if DRAWS_DATA:
        first_draw = DRAWS_DATA[0]['date']  # Most recent draw (list is sorted newest first)
        last_draw = DRAWS_DATA[-1]['date']  # Oldest draw
        print(f"Date range: {last_draw} to {first_draw}")
        print(f"\n⚠️  WARNING: Using RANDOMLY GENERATED sample data!")
        print(f"For accurate analysis, import real data from swisslos.ch")
        print(f"See README.md for instructions on importing real data.\n")


@app.route('/')
def index():
    """Main dashboard page."""
    return render_template('index.html')


@app.route('/api/statistics')
def get_statistics():
    """Get comprehensive statistics."""
    if not DRAWS_DATA:
        return jsonify({'error': 'No data available'}), 404
    
    stats = LottoStatistics(DRAWS_DATA)
    comp_stats = stats.get_comprehensive_stats()
    
    # Convert to JSON-serializable format
    result = {
        'total_draws': comp_stats['total_draws'],
        'date_range': comp_stats['date_range'],
        'hot_numbers': comp_stats['hot_numbers'][:15],
        'cold_numbers': comp_stats['cold_numbers'][:15],
        'sum_statistics': comp_stats['sum_statistics'],
        'distributions': comp_stats['distributions'],
        'frequency_all': comp_stats['frequency']['all_time'],
        'frequency_recent': comp_stats['frequency']['recent_75']
    }
    
    # Convert NumPy types to native Python types
    result = convert_to_native(result)
    
    return jsonify(result)


@app.route('/api/patterns')
def get_patterns():
    """Get pattern analysis."""
    if not DRAWS_DATA:
        return jsonify({'error': 'No data available'}), 404
    
    detector = PatternDetector(DRAWS_DATA)
    patterns = detector.get_all_patterns()
    
    # Convert tuples to strings for JSON and NumPy types to native Python
    result = {
        'consecutive_pairs': {
            f"{k[0]}-{k[1]}": int(v) if isinstance(v, (int, np.integer)) else convert_to_native(v) 
            for k, v in list(patterns['consecutive_pairs'].items())[:15]
        },
        'common_pairs': {
            f"{k[0]}-{k[1]}": int(v['frequency']) if isinstance(v, dict) else int(v) 
            for k, v in list(patterns['common_pairs'].items())[:20]
        },
        'common_triplets': {
            f"{k[0]}-{k[1]}-{k[2]}": int(v['frequency']) if isinstance(v, dict) else int(v) 
            for k, v in list(patterns['common_triplets'].items())[:15]
        },
        'clustering': convert_to_native(patterns['clustering'])
    }
    
    return jsonify(result)


@app.route('/api/scores')
def get_number_scores():
    """Get probability scores for all numbers."""
    if not DRAWS_DATA:
        return jsonify({'error': 'No data available'}), 404
    
    stats = LottoStatistics(DRAWS_DATA)
    scorer = NumberScorer(stats)
    
    scores = scorer.get_all_scores()
    top_numbers = scorer.get_top_numbers(15)
    
    result = {
        'all_scores': convert_to_native(scores),
        'top_numbers': [{'number': int(num), 'score': float(score)} for num, score in top_numbers]
    }
    
    return jsonify(result)


@app.route('/api/generate', methods=['POST'])
def generate_combinations():
    """Generate lottery combinations."""
    if not DRAWS_DATA:
        return jsonify({'error': 'No data available'}), 404
    
    data = request.get_json() or {}
    count = data.get('count', 5)
    strategies = data.get('strategies', None)
    
    generator = CombinationGenerator(DRAWS_DATA)
    combinations = generator.generate_multiple_combinations(count=count, strategies=strategies)
    
    # Format for JSON and convert NumPy types
    result = []
    for combo in combinations:
        result.append({
            'numbers': [int(n) for n in combo['numbers']],
            'lucky_number': int(combo['lucky_number']),
            'strategy': combo['strategy'],
            'confidence': float(combo['confidence_score']),
            'sum': int(combo['sum']),
            'distribution': convert_to_native(combo['distribution']),
            'is_valid': bool(combo['is_valid']),
            'issues': combo['validation_issues']
        })
    
    return jsonify(result)


@app.route('/api/recent-draws')
def get_recent_draws():
    """Get recent draw results."""
    if not DRAWS_DATA:
        return jsonify({'error': 'No data available'}), 404
    
    count = request.args.get('count', 20, type=int)
    recent = DRAWS_DATA[:count]
    
    result = []
    for draw in recent:
        result.append({
            'date': draw['date'].strftime('%Y-%m-%d') if hasattr(draw['date'], 'strftime') else str(draw['date']),
            'numbers': [int(n) for n in draw['numbers']] if isinstance(draw['numbers'], list) else [int(n) for n in draw['numbers'].split(',')],
            'lucky_number': int(draw['lucky_number'])
        })
    
    return jsonify(result)


@app.route('/api/number-details/<int:number>')
def get_number_details(number):
    """Get detailed information about a specific number."""
    if not DRAWS_DATA:
        return jsonify({'error': 'No data available'}), 404
    
    if number < 1 or number > 42:
        return jsonify({'error': 'Invalid number'}), 400
    
    stats = LottoStatistics(DRAWS_DATA)
    scorer = NumberScorer(stats)
    detector = PatternDetector(DRAWS_DATA)
    
    # Get statistics
    comp_stats = stats.get_comprehensive_stats()
    freq_all = comp_stats['frequency']['all_time'][number]
    freq_recent = comp_stats['frequency']['recent_75'][number]
    overdue = comp_stats['overdue'][number]
    
    # Get score
    score = scorer.score_number(number)
    
    # Get associations
    associations = detector.find_number_associations(number, top_n=10)
    
    result = {
        'number': int(number),
        'frequency_all_time': int(freq_all),
        'frequency_recent': int(freq_recent),
        'days_overdue': int(overdue),
        'score': float(score),
        'is_hot': bool(number in comp_stats['hot_numbers']),
        'is_cold': bool(number in comp_stats['cold_numbers']),
        'associations': [{'number': int(n), 'frequency': int(f)} for n, f in associations],
        'average_interval': float(stats.calculate_average_interval(number))
    }
    
    return jsonify(result)


if __name__ == '__main__':
    initialize_data()
    print(f"\n{'='*60}")
    print(f"  Swiss Lotto Analysis Dashboard")
    print(f"{'='*60}")
    print(f"\n  🌐 Dashboard URL: http://{FLASK_CONFIG['host']}:{FLASK_CONFIG['port']}")
    print(f"  📊 Total Draws: {len(DRAWS_DATA)}")
    print(f"\n  Press Ctrl+C to stop the server\n")
    print(f"{'='*60}\n")
    
    app.run(
        host=FLASK_CONFIG['host'],
        port=FLASK_CONFIG['port'],
        debug=FLASK_CONFIG['debug']
    )
