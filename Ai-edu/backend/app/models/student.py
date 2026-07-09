"""Student model for the educational platform"""
from datetime import datetime
from typing import Optional
from enum import Enum


class UserRole(str, Enum):
    """User roles"""
    STUDENT = "student"
    TEACHER = "teacher"
    ADMIN = "admin"


class Student:
    """Student model"""
    
    def __init__(
        self,
        name: str,
        email: str,
        password_hash: str,
        target_exam: str = "JEE Mains",
        class_level: Optional[int] = None,
        _id: Optional[str] = None
    ):
        self._id = _id
        self.name = name
        self.email = email
        self.password_hash = password_hash
        self.target_exam = target_exam
        self.class_level = class_level
        self.role = UserRole.STUDENT.value
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        self.total_tests_taken = 0
        self.average_score = 0.0
        self.weak_topics = []
        self.strong_topics = []
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            '_id': self._id,
            'name': self.name,
            'email': self.email,
            'password_hash': self.password_hash,
            'target_exam': self.target_exam,
            'class_level': self.class_level,
            'role': self.role,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'total_tests_taken': self.total_tests_taken,
            'average_score': self.average_score,
            'weak_topics': self.weak_topics,
            'strong_topics': self.strong_topics
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'Student':
        """Create Student from dictionary"""
        return Student(
            name=data.get('name'),
            email=data.get('email'),
            password_hash=data.get('password_hash'),
            target_exam=data.get('target_exam'),
            class_level=data.get('class_level'),
            _id=data.get('_id')
        )
