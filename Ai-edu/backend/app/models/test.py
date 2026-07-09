"""Test model for the educational platform"""
from datetime import datetime
from typing import List, Optional


class Test:
    """Test model"""
    
    def __init__(
        self,
        title: str,
        description: str,
        questions: List[str],  # Question IDs
        subject: Optional[str] = None,
        difficulty: Optional[str] = None,
        exam: Optional[str] = None,
        duration_minutes: int = 60,
        total_questions: Optional[int] = None,
        _id: Optional[str] = None
    ):
        self._id = _id
        self.title = title
        self.description = description
        self.questions = questions
        self.subject = subject
        self.difficulty = difficulty
        self.exam = exam
        self.duration_minutes = duration_minutes
        self.total_questions = total_questions or len(questions)
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        self.is_published = False
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            '_id': self._id,
            'title': self.title,
            'description': self.description,
            'questions': self.questions,
            'subject': self.subject,
            'difficulty': self.difficulty,
            'exam': self.exam,
            'duration_minutes': self.duration_minutes,
            'total_questions': self.total_questions,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'is_published': self.is_published
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'Test':
        """Create Test from dictionary"""
        return Test(
            title=data.get('title'),
            description=data.get('description'),
            questions=data.get('questions', []),
            subject=data.get('subject'),
            difficulty=data.get('difficulty'),
            exam=data.get('exam'),
            duration_minutes=data.get('duration_minutes', 60),
            total_questions=data.get('total_questions'),
            _id=data.get('_id')
        )
