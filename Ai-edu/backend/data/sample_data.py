"""Sample question data for testing"""
import json
from app.models.question import Question


SAMPLE_QUESTIONS = [
    # Physics - Kinematics
    {
        "question": "A car accelerates uniformly from rest. If it travels 50m in the first 5 seconds, what is its acceleration?",
        "options": ["2 m/s²", "4 m/s²", "5 m/s²", "10 m/s²"],
        "correct_answer": "4 m/s²",
        "subject": "Physics",
        "topic": "Kinematics",
        "difficulty": "Easy",
        "year": 2022,
        "exam": "JEE Mains",
        "explanation": "Using s = ut + 0.5at², where u=0, s=50m, t=5s: 50 = 0 + 0.5*a*25, so a = 4 m/s²",
        "solution_steps": ["Use kinematic equation s = ut + 0.5at²", "u = 0 (starts from rest)", "50 = 0.5*a*25", "a = 4 m/s²"]
    },
    {
        "question": "A projectile is launched at 45 degrees with initial velocity 20 m/s. What is the maximum height?",
        "options": ["10m", "5m", "15m", "20m"],
        "correct_answer": "10m",
        "subject": "Physics",
        "topic": "Kinematics",
        "difficulty": "Medium",
        "year": 2021,
        "exam": "JEE Mains",
        "explanation": "Max height occurs when vertical component of velocity = 0. Using v² = u² - 2gh."
    },
    # Physics - Thermodynamics
    {
        "question": "What is the Celsius equivalent of 0 Kelvin?",
        "options": ["-273°C", "-273.15°C", "-100°C", "0°C"],
        "correct_answer": "-273.15°C",
        "subject": "Physics",
        "topic": "Thermodynamics",
        "difficulty": "Easy",
        "year": 2023,
        "exam": "NEET"
    },
    # Chemistry - Atomic Structure
    {
        "question": "Which of the following has the highest electron affinity?",
        "options": ["Cl", "F", "Br", "I"],
        "correct_answer": "Cl",
        "subject": "Chemistry",
        "topic": "Atomic Structure",
        "difficulty": "Medium",
        "year": 2022,
        "exam": "JEE Mains"
    },
    # Chemistry - Thermochemistry
    {
        "question": "Which of the following is an exothermic process?",
        "options": ["Dissolution of NH4Cl", "Melting of ice", "Evaporation of water", "Combustion of wood"],
        "correct_answer": "Combustion of wood",
        "subject": "Chemistry",
        "topic": "Thermochemistry",
        "difficulty": "Easy",
        "year": 2023,
        "exam": "NEET"
    },
    # Mathematics - Algebra
    {
        "question": "If 2x + 3 = 11, then x is:",
        "options": ["2", "3", "4", "5"],
        "correct_answer": "4",
        "subject": "Mathematics",
        "topic": "Algebra",
        "difficulty": "Easy",
        "year": 2023,
        "exam": "JEE Mains"
    },
    # Mathematics - Calculus
    {
        "question": "What is the derivative of x³ + 2x² + 5?",
        "options": ["3x² + 4x", "3x² + 4x + 5", "x² + 2x", "3x² + 4x + C"],
        "correct_answer": "3x² + 4x",
        "subject": "Mathematics",
        "topic": "Calculus",
        "difficulty": "Medium",
        "year": 2022,
        "exam": "JEE Mains"
    },
    # Biology - Cell Biology
    {
        "question": "Which organelle is responsible for cellular respiration?",
        "options": ["Nucleus", "Mitochondria", "Ribosome", "Golgi apparatus"],
        "correct_answer": "Mitochondria",
        "subject": "Biology",
        "topic": "Cell Biology",
        "difficulty": "Easy",
        "year": 2023,
        "exam": "NEET"
    },
    # Biology - Genetics
    {
        "question": "In humans, blood type is controlled by:",
        "options": ["One gene", "Two genes", "Three genes", "Four genes"],
        "correct_answer": "Three genes",
        "subject": "Biology",
        "topic": "Genetics",
        "difficulty": "Medium",
        "year": 2022,
        "exam": "NEET"
    }
]


def get_sample_questions():
    """Get sample questions as Question objects"""
    return [Question(**q) for q in SAMPLE_QUESTIONS]


def export_sample_questions_to_json(filename: str = "sample_questions.json"):
    """Export sample questions to JSON file"""
    with open(filename, 'w') as f:
        json.dump(SAMPLE_QUESTIONS, f, indent=2)


if __name__ == "__main__":
    export_sample_questions_to_json()
    print(f"Exported {len(SAMPLE_QUESTIONS)} sample questions to sample_questions.json")
