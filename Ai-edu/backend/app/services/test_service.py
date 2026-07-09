"""Test generation service"""
import random
from typing import List, Optional
from bson.objectid import ObjectId
from app.core.database import Database
from app.models.test import Test
from app.services.question_service import QuestionService


class TestGenerationService:
    """Service for dynamic test generation"""
    
    def __init__(self):
        self.db = Database.get_database()
        self.tests_collection = self.db['tests']
        self.question_service = QuestionService()
    
    def generate_test(
        self,
        title: str,
        num_questions: int = 50,
        subject: Optional[str] = None,
        difficulty: Optional[str] = None,
        exam: Optional[str] = None,
        topics: Optional[List[str]] = None,
        description: str = "Generated test"
    ) -> Optional[str]:
        """Generate a test dynamically"""
        
        # Get questions matching criteria
        questions = self.question_service.filter_questions(
            subject=subject,
            difficulty=difficulty,
            exam=exam,
            limit=1000  # Get max available
        )
        
        # Filter by topics if specified
        if topics:
            questions = [q for q in questions if q.topic in topics]
        
        # Select random questions
        if len(questions) < num_questions:
            selected_questions = questions
        else:
            selected_questions = random.sample(questions, num_questions)
        
        question_ids = [str(q._id) for q in selected_questions]
        
        # Create test
        test = Test(
            title=title,
            description=description,
            questions=question_ids,
            subject=subject,
            difficulty=difficulty,
            exam=exam,
            total_questions=len(question_ids)
        )
        
        result = self.tests_collection.insert_one(test.to_dict())
        return str(result.inserted_id)
    
    def generate_adaptive_test(
        self,
        student_id: str,
        num_questions: int = 30,
        exam: str = "JEE Mains"
    ) -> Optional[str]:
        """Generate adaptive test based on student's weak topics"""
        
        # Get student's weak topics
        students = self.db['students']
        student = students.find_one({'_id': ObjectId(student_id)})
        
        if not student:
            return None
        
        weak_topics = student.get('weak_topics', [])
        
        # Get more questions from weak topics (70% from weak, 30% from others)
        weak_questions = []
        other_questions = []
        
        if weak_topics:
            for topic in weak_topics[:3]:  # Top 3 weak topics
                questions = self.question_service.filter_questions(
                    topic=topic,
                    exam=exam,
                    limit=100
                )
                weak_questions.extend(questions)
        
        # Get general questions
        all_questions = self.question_service.filter_questions(exam=exam, limit=500)
        other_questions = [q for q in all_questions if q.topic not in weak_topics]
        
        # Select questions
        weak_count = int(num_questions * 0.7)
        other_count = num_questions - weak_count
        
        selected = []
        if weak_questions:
            selected.extend(random.sample(weak_questions, min(weak_count, len(weak_questions))))
        if other_questions:
            selected.extend(random.sample(other_questions, min(other_count, len(other_questions))))
        
        question_ids = [str(q._id) for q in selected]
        
        # Create test
        test = Test(
            title=f"Adaptive Test - {exam}",
            description=f"Personalized test focusing on weak topics",
            questions=question_ids,
            exam=exam,
            total_questions=len(question_ids)
        )
        
        result = self.tests_collection.insert_one(test.to_dict())
        return str(result.inserted_id)
    
    def get_test(self, test_id: str) -> Optional[Test]:
        """Get a test by ID"""
        try:
            doc = self.tests_collection.find_one({'_id': ObjectId(test_id)})
            if doc:
                doc['_id'] = str(doc['_id'])
                return Test.from_dict(doc)
        except:
            pass
        return None
    
    def get_test_questions(self, test_id: str) -> List[dict]:
        """Get all questions for a test"""
        test = self.get_test(test_id)
        if not test:
            return []
        
        questions = []
        for qid in test.questions:
            question = self.question_service.get_question(qid)
            if question:
                questions.append(question.to_dict())
        
        return questions
