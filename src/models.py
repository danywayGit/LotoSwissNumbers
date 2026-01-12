"""Database models for Swiss Lotto data."""

from sqlalchemy import create_engine, Column, Integer, String, Date, Float, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import json

Base = declarative_base()


class Draw(Base):
    """Represents a single Swiss Lotto draw."""
    
    __tablename__ = "draws"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    draw_date = Column(Date, nullable=False, unique=True, index=True)
    
    # Main numbers (stored as comma-separated string)
    numbers = Column(String(20), nullable=False)  # e.g., "2,14,24,28,31,37"
    lucky_number = Column(Integer, nullable=False)
    
    # Jackpot information
    jackpot_amount = Column(Integer, nullable=True)
    
    # Calculated statistics
    sum_total = Column(Integer, nullable=False)
    root_sum = Column(Integer, nullable=False)
    odd_count = Column(Integer, nullable=False)
    even_count = Column(Integer, nullable=False)
    high_count = Column(Integer, nullable=False)
    low_count = Column(Integer, nullable=False)
    consecutive_count = Column(Integer, default=0)
    range_span = Column(Integer, nullable=False)
    mean_value = Column(Float, nullable=False)
    std_dev = Column(Float, nullable=False)
    
    def __repr__(self):
        return f"<Draw(date={self.draw_date}, numbers={self.numbers}, lucky={self.lucky_number})>"
    
    def get_numbers_list(self):
        """Return numbers as a list of integers."""
        return [int(n) for n in self.numbers.split(",")]
    
    @staticmethod
    def set_numbers_list(numbers_list):
        """Convert list of numbers to comma-separated string."""
        return ",".join(map(str, sorted(numbers_list)))


class NumberStatistic(Base):
    """Statistical data for each number (1-42)."""
    
    __tablename__ = "number_statistics"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    number = Column(Integer, nullable=False, unique=True, index=True)
    
    # Frequency data
    total_frequency = Column(Integer, default=0)
    recent_frequency = Column(Integer, default=0)  # Last 75 draws
    short_term_frequency = Column(Integer, default=0)  # Last 20 draws
    
    # Timing data
    last_drawn_date = Column(Date, nullable=True)
    days_overdue = Column(Integer, default=0)
    avg_interval = Column(Float, default=0.0)
    max_gap = Column(Integer, default=0)
    
    # Classification
    is_hot = Column(Boolean, default=False)
    is_cold = Column(Boolean, default=False)
    hot_rank = Column(Integer, nullable=True)
    cold_rank = Column(Integer, nullable=True)
    
    def __repr__(self):
        return f"<NumberStatistic(number={self.number}, freq={self.total_frequency}, overdue={self.days_overdue})>"


class NumberPair(Base):
    """Common number pairs that appear together."""
    
    __tablename__ = "number_pairs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    number1 = Column(Integer, nullable=False, index=True)
    number2 = Column(Integer, nullable=False, index=True)
    frequency = Column(Integer, default=0)
    last_drawn_date = Column(Date, nullable=True)
    is_consecutive = Column(Boolean, default=False)
    
    def __repr__(self):
        return f"<NumberPair({self.number1}-{self.number2}, freq={self.frequency})>"


class NumberTriplet(Base):
    """Common number triplets that appear together."""
    
    __tablename__ = "number_triplets"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    number1 = Column(Integer, nullable=False)
    number2 = Column(Integer, nullable=False)
    number3 = Column(Integer, nullable=False)
    frequency = Column(Integer, default=0)
    last_drawn_date = Column(Date, nullable=True)
    
    def __repr__(self):
        return f"<NumberTriplet({self.number1}-{self.number2}-{self.number3}, freq={self.frequency})>"


class PredictionLog(Base):
    """Log of generated predictions for tracking accuracy."""
    
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    generated_date = Column(Date, nullable=False, default=datetime.now)
    target_draw_date = Column(Date, nullable=True)
    
    # Predicted numbers
    numbers = Column(String(20), nullable=False)
    lucky_number = Column(Integer, nullable=False)
    
    # Prediction metadata
    confidence_score = Column(Float, default=0.0)
    strategy_used = Column(String(50), nullable=True)
    
    # Result tracking
    actual_matches = Column(Integer, nullable=True)
    lucky_match = Column(Boolean, nullable=True)
    is_winner = Column(Boolean, default=False)
    
    def __repr__(self):
        return f"<Prediction(date={self.generated_date}, numbers={self.numbers})>"


# Database utility functions
def get_engine(database_url):
    """Create database engine."""
    return create_engine(database_url, echo=False)


def init_database(database_url):
    """Initialize database schema."""
    engine = get_engine(database_url)
    Base.metadata.create_all(engine)
    return engine


def get_session(engine):
    """Get database session."""
    Session = sessionmaker(bind=engine)
    return Session()
