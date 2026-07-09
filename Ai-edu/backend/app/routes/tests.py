"""Test routes API"""
from fastapi import APIRouter, HTTPException
from typing import List, Optional
from app.schemas.schema import TestCreate, TestResponse, TestSubmit, TestResultResponse
from app.services.test_service import TestGenerationService
from app.services.analytics_service import AnalyticsService
from app.core.database import Database
from bson.objectid import ObjectId

router = APIRouter(prefix="/tests", tags=["Tests"])
test_service = TestGenerationService()
analytics_service = AnalyticsService()
db = Database.get_database()


@router.post("/generate", response_model=dict)
async def generate_test(test_data: TestCreate):
    """Generate a dynamic test"""
    test_id = test_service.generate_test(
        title=test_data.title,
        num_questions=test_data.num_questions,
        subject=test_data.subject,
        difficulty=test_data.difficulty,
        exam=test_data.exam,
        topics=test_data.topics,
        description=test_data.description
    )
    
    if not test_id:
        raise HTTPException(status_code=400, detail="Could not generate test")
    
    return {"test_id": test_id, "message": "Test generated successfully"}


@router.post("/adaptive/{student_id}", response_model=dict)
async def generate_adaptive_test(student_id: str, exam: str = "JEE Mains", num_questions: int = 30):
    """Generate an adaptive test based on student's performance"""
    test_id = test_service.generate_adaptive_test(student_id, num_questions, exam)
    
    if not test_id:
        raise HTTPException(status_code=400, detail="Could not generate adaptive test")
    
    return {"test_id": test_id, "message": "Adaptive test generated successfully"}


@router.get("/{test_id}", response_model=TestResponse)
async def get_test(test_id: str):
    """Get a test by ID"""
    test = test_service.get_test(test_id)
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")
    
    return {
        "id": test_id,
        "title": test.title,
        "description": test.description,
        "total_questions": test.total_questions,
        "subject": test.subject,
        "difficulty": test.difficulty,
        "exam": test.exam
    }


@router.get("/{test_id}/questions")
async def get_test_questions(test_id: str):
    """Get all questions for a test"""
    questions = test_service.get_test_questions(test_id)
    if not questions:
        raise HTTPException(status_code=404, detail="Test not found")
    return {"questions": questions}


@router.post("/{test_id}/submit", response_model=TestResultResponse)
async def submit_test(test_id: str, submission: TestSubmit):
    """Submit test answers and record result"""
    
    test = test_service.get_test(test_id)
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")
    
    # Calculate score
    correct_count = 0
    results_collection = db['test_results']
    questions_collection = db['questions']
    
    answers_data = []
    for answer in submission.answers:
        # Get question to verify answer
        try:
            question = questions_collection.find_one({'_id': ObjectId(answer.question_id)})
            if question:
                is_correct = (answer.selected_answer == question.get('correct_answer'))
                if is_correct:
                    correct_count += 1
                
                answers_data.append({
                    'question_id': answer.question_id,
                    'selected_answer': answer.selected_answer,
                    'is_correct': is_correct,
                    'time_taken_seconds': answer.time_taken_seconds
                })
        except:
            pass
    
    # Calculate metrics
    total_questions = len(test.questions)
    score = (correct_count / total_questions * 100) if total_questions > 0 else 0
    accuracy = score
    
    # Store result
    result_doc = {
        'student_id': submission.test_id.split('_')[0],  # Extract student_id if available
        'test_id': test_id,
        'answers': answers_data,
        'score': score,
        'total_questions': total_questions,
        'correct_answers': correct_count,
        'accuracy': accuracy,
        'created_at': db.datetime.datetime.utcnow()
    }
    
    insert_result = results_collection.insert_one(result_doc)
    result_id = str(insert_result.inserted_id)
    
    return {
        "id": result_id,
        "test_id": test_id,
        "student_id": result_doc['student_id'],
        "score": score,
        "accuracy": accuracy,
        "correct_answers": correct_count,
        "total_questions": total_questions,
        "created_at": result_doc['created_at']
    }
