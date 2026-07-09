"""Question routes API"""
from fastapi import APIRouter, Query, HTTPException
from typing import List, Optional
from app.schemas.schema import QuestionCreate, QuestionResponse
from app.services.question_service import QuestionService
from app.models.question import Question

router = APIRouter(prefix="/questions", tags=["Questions"])
question_service = QuestionService()


@router.post("/", response_model=dict)
async def create_question(question_data: QuestionCreate):
    """Create a new question"""
    question = Question(
        question=question_data.question,
        options=question_data.options,
        correct_answer=question_data.correct_answer,
        subject=question_data.subject,
        topic=question_data.topic,
        difficulty=question_data.difficulty,
        year=question_data.year,
        exam=question_data.exam,
        explanation=question_data.explanation,
        solution_steps=question_data.solution_steps,
        tags=question_data.tags
    )
    question_id = question_service.create_question(question)
    return {"id": question_id, "message": "Question created successfully"}


@router.get("/{question_id}", response_model=QuestionResponse)
async def get_question(question_id: str):
    """Get a question by ID"""
    question = question_service.get_question(question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    return {
        "id": question_id,
        "question": question.question,
        "options": question.options,
        "subject": question.subject,
        "topic": question.topic,
        "difficulty": question.difficulty,
        "year": question.year,
        "exam": question.exam,
        "explanation": question.explanation,
        "tags": question.tags
    }


@router.get("/", response_model=List[QuestionResponse])
async def list_questions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    subject: Optional[str] = None,
    topic: Optional[str] = None,
    difficulty: Optional[str] = None,
    exam: Optional[str] = None
):
    """List questions with filters"""
    if subject or topic or difficulty or exam:
        questions = question_service.filter_questions(
            subject=subject,
            topic=topic,
            difficulty=difficulty,
            exam=exam,
            limit=limit
        )
    else:
        questions = question_service.get_all_questions(skip=skip, limit=limit)
    
    return [
        {
            "id": str(q._id) if q._id else "",
            "question": q.question,
            "options": q.options,
            "subject": q.subject,
            "topic": q.topic,
            "difficulty": q.difficulty,
            "year": q.year,
            "exam": q.exam,
            "explanation": q.explanation,
            "tags": q.tags
        }
        for q in questions
    ]


@router.put("/{question_id}")
async def update_question(question_id: str, question_data: QuestionCreate):
    """Update a question"""
    result = question_service.update_question(question_id, question_data.dict(exclude_unset=True))
    if not result:
        raise HTTPException(status_code=404, detail="Question not found")
    return {"message": "Question updated successfully"}


@router.delete("/{question_id}")
async def delete_question(question_id: str):
    """Delete a question"""
    result = question_service.delete_question(question_id)
    if not result:
        raise HTTPException(status_code=404, detail="Question not found")
    return {"message": "Question deleted successfully"}


@router.get("/topics/{subject}", response_model=List[str])
async def get_topics(subject: str):
    """Get all topics for a subject"""
    topics = question_service.get_topics_by_subject(subject)
    return topics
