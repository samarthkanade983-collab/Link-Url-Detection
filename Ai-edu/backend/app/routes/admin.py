"""Admin route for management functions"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import List
import csv
import io
from app.services.question_service import QuestionService
from app.models.question import Question
from app.core.database import Database

router = APIRouter(prefix="/admin", tags=["Admin"])
question_service = QuestionService()
db = Database.get_database()


@router.post("/questions/import-csv")
async def import_questions_csv(file: UploadFile = File(...)):
    """Import questions from CSV file"""
    try:
        contents = await file.read()
        stream = io.StringIO(contents.decode())
        reader = csv.DictReader(stream)
        
        imported_count = 0
        for row in reader:
            try:
                question = Question(
                    question=row.get('question', ''),
                    options=row.get('options', '').split('|'),
                    correct_answer=row.get('correct_answer', ''),
                    subject=row.get('subject', ''),
                    topic=row.get('topic', ''),
                    difficulty=row.get('difficulty', ''),
                    year=int(row.get('year', 2024)),
                    exam=row.get('exam', ''),
                    explanation=row.get('explanation'),
                    solution_steps=row.get('solution_steps', '').split('|') if row.get('solution_steps') else [],
                    tags=row.get('tags', '').split('|') if row.get('tags') else []
                )
                question_service.create_question(question)
                imported_count += 1
            except Exception as e:
                print(f"Error importing row: {e}")
        
        return {"message": f"Imported {imported_count} questions successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/stats")
async def get_platform_stats():
    """Get platform statistics"""
    try:
        stats = {
            'total_questions': db['questions'].count_documents({}),
            'total_tests': db['tests'].count_documents({}),
            'total_students': db['students'].count_documents({}),
            'total_results': db['test_results'].count_documents({}),
        }
        
        # Questions by subject
        questions_by_subject = db['questions'].aggregate([
            {'$group': {'_id': '$subject', 'count': {'$sum': 1}}}
        ])
        stats['questions_by_subject'] = {item['_id']: item['count'] for item in questions_by_subject}
        
        # Questions by exam
        questions_by_exam = db['questions'].aggregate([
            {'$group': {'_id': '$exam', 'count': {'$sum': 1}}}
        ])
        stats['questions_by_exam'] = {item['_id']: item['count'] for item in questions_by_exam}
        
        return stats
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/questions/{question_id}")
async def delete_question(question_id: str):
    """Delete a question by ID"""
    result = question_service.delete_question(question_id)
    if not result:
        raise HTTPException(status_code=404, detail="Question not found")
    return {"message": "Question deleted successfully"}


@router.post("/backup")
async def backup_database():
    """Create database backup (for simple implementation)"""
    try:
        collections_data = {}
        for collection_name in db.list_collection_names():
            collections_data[collection_name] = list(db[collection_name].find({}))
        
        # In a real system, you would save this to a file or external storage
        return {"message": "Backup created", "collections": len(collections_data)}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
