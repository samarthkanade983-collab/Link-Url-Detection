"""Utility to import questions from CSV"""
import csv
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.models.question import Question
from app.services.question_service import QuestionService
from app.core.database import Database, init_collections


def import_questions_from_csv(csv_file: str):
    """Import questions from CSV file"""
    
    print(f"📥 Importing questions from {csv_file}...")
    
    # Initialize database
    Database.connect()
    init_collections()
    
    service = QuestionService()
    count = 0
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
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
                        explanation=row.get('explanation', ''),
                        solution_steps=row.get('solution_steps', '').split('|') if row.get('solution_steps') else [],
                        tags=row.get('tags', '').split('|') if row.get('tags') else []
                    )
                    
                    service.create_question(question)
                    count += 1
                    print(f"✓ Imported question {count}")
                
                except Exception as e:
                    print(f"✗ Error importing row: {e}")
        
        print(f"\n✓ Successfully imported {count} questions")
        
    except FileNotFoundError:
        print(f"✗ File not found: {csv_file}")
    except Exception as e:
        print(f"✗ Error: {e}")
    finally:
        Database.disconnect()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        csv_file = sys.argv[1]
    else:
        csv_file = "questions.csv"
    
    import_questions_from_csv(csv_file)
