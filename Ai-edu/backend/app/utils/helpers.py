"""Common utility functions"""
from datetime import datetime, timedelta
from typing import Optional
import random
import string


def generate_token(length: int = 32) -> str:
    """Generate a random token"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


def calculate_accuracy(correct: int, total: int) -> float:
    """Calculate accuracy percentage"""
    if total == 0:
        return 0.0
    return (correct / total) * 100


def get_difficulty_weight(difficulty: str) -> float:
    """Get weight/multiplier for difficulty level"""
    weights = {
        'Easy': 1.0,
        'Medium': 1.5,
        'Hard': 2.0
    }
    return weights.get(difficulty, 1.0)


def calculate_score(correct_answers: int, total_questions: int, max_score: int = 100) -> float:
    """Calculate test score"""
    return (correct_answers / total_questions) * max_score if total_questions > 0 else 0


def format_duration(seconds: int) -> str:
    """Format seconds to human-readable time"""
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes}m {secs}s"


def get_date_range(days: int = 30) -> tuple:
    """Get date range for the last N days"""
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    return start_date, end_date
