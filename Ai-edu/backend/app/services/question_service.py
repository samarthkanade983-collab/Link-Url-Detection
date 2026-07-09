"""Question service for managing questions"""
from typing import List, Optional, Dict
from bson.objectid import ObjectId
from app.core.database import Database
from app.models.question import Question, DifficultyLevel, Exam, Subject


class QuestionService:
    """Service for question management"""
    
    def __init__(self):
        self.db = Database.get_database()
        self.collection = self.db['questions']
    
    def create_question(self, question: Question) -> str:
        """Create a new question"""
        result = self.collection.insert_one(question.to_dict())
        return str(result.inserted_id)
    
    def get_question(self, question_id: str) -> Optional[Question]:
        """Get a question by ID"""
        try:
            doc = self.collection.find_one({'_id': ObjectId(question_id)})
            if doc:
                doc['_id'] = str(doc['_id'])
                return Question.from_dict(doc)
        except:
            pass
        return None
    
    def get_all_questions(self, skip: int = 0, limit: int = 100) -> List[Question]:
        """Get all questions with pagination"""
        questions = []
        for doc in self.collection.find().skip(skip).limit(limit):
            doc['_id'] = str(doc['_id'])
            questions.append(Question.from_dict(doc))
        return questions
    
    def filter_questions(
        self,
        subject: Optional[str] = None,
        topic: Optional[str] = None,
        difficulty: Optional[str] = None,
        exam: Optional[str] = None,
        year: Optional[int] = None,
        limit: int = 100
    ) -> List[Question]:
        """Filter questions by criteria"""
        query = {}
        
        if subject:
            query['subject'] = subject
        if topic:
            query['topic'] = topic
        if difficulty:
            query['difficulty'] = difficulty
        if exam:
            query['exam'] = exam
        if year:
            query['year'] = year
        
        questions = []
        for doc in self.collection.find(query).limit(limit):
            doc['_id'] = str(doc['_id'])
            questions.append(Question.from_dict(doc))
        
        return questions
    
    def update_question(self, question_id: str, update_data: dict) -> bool:
        """Update a question"""
        try:
            result = self.collection.update_one(
                {'_id': ObjectId(question_id)},
                {'$set': update_data}
            )
            return result.modified_count > 0
        except:
            return False
    
    def delete_question(self, question_id: str) -> bool:
        """Delete a question"""
        try:
            result = self.collection.delete_one({'_id': ObjectId(question_id)})
            return result.deleted_count > 0
        except:
            return False
    
    def get_topics_by_subject(self, subject: str) -> List[str]:
        """Get all topics for a subject"""
        topics = self.collection.distinct('topic', {'subject': subject})
        return topics
    
    def get_question_count_by_filter(
        self,
        subject: Optional[str] = None,
        topic: Optional[str] = None,
        difficulty: Optional[str] = None,
        exam: Optional[str] = None
    ) -> int:
        """Get count of questions matching filter"""
        query = {}
        if subject:
            query['subject'] = subject
        if topic:
            query['topic'] = topic
        if difficulty:
            query['difficulty'] = difficulty
        if exam:
            query['exam'] = exam
        
        return self.collection.count_documents(query)
