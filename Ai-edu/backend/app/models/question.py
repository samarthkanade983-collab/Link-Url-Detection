"""Question model for the educational platform"""
from datetime import datetime
from typing import List, Optional
from enum import Enum


class DifficultyLevel(str, Enum):
    """Question difficulty levels"""
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"


class Exam(str, Enum):
    """Exam types"""
    JEE_MAINS = "JEE Mains"
    JEE_ADVANCED = "JEE Advanced"
    NEET = "NEET"
    SCHOOL = "School"


class Subject(str, Enum):
    """Subject categories"""
    PHYSICS = "Physics"
    CHEMISTRY = "Chemistry"
    MATHEMATICS = "Math"
    BIOLOGY = "Biology"
    ENGLISH = "English"
    HISTORY = "History"
    GEOGRAPHY = "Geography"
    CIVICS = "Civics"


class Question:
    """Question model"""
    
    def __init__(
        self,
        question: str,
        options: List[str],
        correct_answer: str,
        subject: Subject,
        topic: str,
        difficulty: DifficultyLevel,
        year: int,
        exam: Exam,
        explanation: Optional[str] = None,
        solution_steps: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
        _id: Optional[str] = None
    ):
        self._id = _id
        self.question = question
        self.options = options
        self.correct_answer = correct_answer
        self.subject = subject
        self.topic = topic
        self.difficulty = difficulty
        self.year = year
        self.exam = exam
        self.explanation = explanation
        self.solution_steps = solution_steps or []
        self.tags = tags or []
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            '_id': self._id,
            'question': self.question,
            'options': self.options,
            'correct_answer': self.correct_answer,
            'subject': self.subject.value if isinstance(self.subject, Subject) else self.subject,
            'topic': self.topic,
            'difficulty': self.difficulty.value if isinstance(self.difficulty, DifficultyLevel) else self.difficulty,
            'year': self.year,
            'exam': self.exam.value if isinstance(self.exam, Exam) else self.exam,
            'explanation': self.explanation,
            'solution_steps': self.solution_steps,
            'tags': self.tags,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'Question':
        """Create Question from dictionary"""
        return Question(
            question=data.get('question'),
            options=data.get('options', []),
            correct_answer=data.get('correct_answer'),
            subject=data.get('subject'),
            topic=data.get('topic'),
            difficulty=data.get('difficulty'),
            year=data.get('year'),
            exam=data.get('exam'),
            explanation=data.get('explanation'),
            solution_steps=data.get('solution_steps'),
            tags=data.get('tags'),
            _id=data.get('_id')
        )
