"""Pydantic schemas for request/response validation"""
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class QuestionCreate(BaseModel):
    """Schema for creating a question"""
    question: str
    options: List[str]
    correct_answer: str
    subject: str
    topic: str
    difficulty: str
    year: int
    exam: str
    explanation: Optional[str] = None
    solution_steps: Optional[List[str]] = None
    tags: Optional[List[str]] = None


class QuestionResponse(BaseModel):
    """Schema for question response"""
    id: str
    question: str
    options: List[str]
    subject: str
    topic: str
    difficulty: str
    year: int
    exam: str
    explanation: Optional[str] = None
    tags: Optional[List[str]] = None


class TestCreate(BaseModel):
    """Schema for creating a test"""
    title: str
    description: str
    num_questions: int = 50
    subject: Optional[str] = None
    difficulty: Optional[str] = None
    exam: Optional[str] = None
    topics: Optional[List[str]] = None


class TestResponse(BaseModel):
    """Schema for test response"""
    id: str
    title: str
    description: str
    total_questions: int
    subject: Optional[str] = None
    difficulty: Optional[str] = None
    exam: Optional[str] = None


class AnswerSubmit(BaseModel):
    """Schema for submitting an answer"""
    question_id: str
    selected_answer: str
    time_taken_seconds: int = 0


class TestSubmit(BaseModel):
    """Schema for submitting test results"""
    test_id: str
    answers: List[AnswerSubmit]


class StudentCreate(BaseModel):
    """Schema for creating a student"""
    name: str
    email: str
    password: str
    target_exam: str = "JEE Mains"
    class_level: Optional[int] = None


class StudentResponse(BaseModel):
    """Schema for student response"""
    id: str
    name: str
    email: str
    target_exam: str
    class_level: Optional[int] = None
    total_tests_taken: int
    average_score: float


class AnalyticsResponse(BaseModel):
    """Schema for analytics response"""
    total_tests: int
    average_score: float
    average_accuracy: float
    weak_topics: List[str]
    strong_topics: List[str]


class TestResultResponse(BaseModel):
    """Schema for test result response"""
    id: str
    test_id: str
    student_id: str
    score: float
    accuracy: float
    correct_answers: int
    total_questions: int
    created_at: datetime
