"""Test result model for the educational platform"""
from datetime import datetime
from typing import List, Optional, Dict


class Answer:
    """Answer to a question"""
    
    def __init__(
        self,
        question_id: str,
        selected_answer: str,
        is_correct: bool,
        time_taken_seconds: int = 0
    ):
        self.question_id = question_id
        self.selected_answer = selected_answer
        self.is_correct = is_correct
        self.time_taken_seconds = time_taken_seconds
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            'question_id': self.question_id,
            'selected_answer': self.selected_answer,
            'is_correct': self.is_correct,
            'time_taken_seconds': self.time_taken_seconds
        }


class TestResult:
    """Test result model"""
    
    def __init__(
        self,
        student_id: str,
        test_id: str,
        answers: List[Answer],
        score: float,
        total_questions: int,
        correct_answers: int,
        _id: Optional[str] = None
    ):
        self._id = _id
        self.student_id = student_id
        self.test_id = test_id
        self.answers = answers
        self.score = score
        self.total_questions = total_questions
        self.correct_answers = correct_answers
        self.accuracy = (correct_answers / total_questions * 100) if total_questions > 0 else 0
        self.created_at = datetime.utcnow()
        self.subject_scores: Dict[str, float] = {}
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            '_id': self._id,
            'student_id': self.student_id,
            'test_id': self.test_id,
            'answers': [a.to_dict() for a in self.answers],
            'score': self.score,
            'total_questions': self.total_questions,
            'correct_answers': self.correct_answers,
            'accuracy': self.accuracy,
            'created_at': self.created_at,
            'subject_scores': self.subject_scores
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'TestResult':
        """Create TestResult from dictionary"""
        answers = [Answer(**a) for a in data.get('answers', [])]
        return TestResult(
            student_id=data.get('student_id'),
            test_id=data.get('test_id'),
            answers=answers,
            score=data.get('score', 0),
            total_questions=data.get('total_questions', 0),
            correct_answers=data.get('correct_answers', 0),
            _id=data.get('_id')
        )
