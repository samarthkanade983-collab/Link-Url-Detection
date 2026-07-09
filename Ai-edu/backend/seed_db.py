"""Utility script to seed the database with sample data"""
import sys
sys.path.insert(0, '/backend')

from app.core.database import Database, init_collections
from app.services.question_service import QuestionService
from backend.data.sample_data import get_sample_questions


def seed_database():
    """Seed database with sample questions"""
    print("📊 Seeding database with sample data...")
    
    # Initialize database
    Database.connect()
    init_collections()
    
    # Get service
    question_service = QuestionService()
    
    # Insert sample questions
    sample_questions = get_sample_questions()
    for question in sample_questions:
        question_id = question_service.create_question(question)
        print(f"✓ Created question: {question_id}")
    
    print(f"\n✓ Successfully seeded {len(sample_questions)} questions")
    Database.disconnect()


if __name__ == "__main__":
    seed_database()
