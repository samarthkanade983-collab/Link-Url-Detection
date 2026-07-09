# AI-Powered Educational Platform

Complete full-stack educational platform for school (Class 1-10) and competitive exams (JEE/NEET).

## Features

### 1. **Comprehensive Question Bank**
- 1000+ Previous Year Questions (PYQs) from:
  - JEE Mains (last 10 years)
  - JEE Advanced (last 10 years)
  - NEET (last 10 years)
- Structured question format with metadata:
  - Subject, Topic, Difficulty, Year, Exam Type
  - Detailed explanations and solution steps
  - Tagging and categorization

### 2. **Smart Test Generation**
- **Dynamic Test Generation**: Create tests with custom filters
  - Subject, Topic, Difficulty, Exam Type
  - Configurable number of questions
- **Adaptive Tests**: Personalized tests based on weak topics
- **Exam Simulation**: Real exam-like interface with time limits

### 3. **Analytics Dashboard**
- Performance tracking by:
  - Subject and Topic
  - Difficulty Level
  - Time trends
- Weak topic identification
- Strong topic recognition
- Comparative analytics across students

### 4. **AI Recommendation System**
- Personalized test recommendations
- Adaptive difficulty progression
- Resource suggestions based on weak areas
- Performance trend analysis

### 5. **Admin Panel**
- Upload questions (CSV/JSON)
- Edit/Delete questions
- Tag and categorize questions
- View platform analytics

## Tech Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: MongoDB
- **ORM**: PyMongo
- **Auth**: JWT tokens
- **ML**: Scikit-learn, NumPy, Pandas

### Frontend
- **Framework**: React with Next.js
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **State**: Zustand
- **API Client**: Axios
- **Charts**: Recharts

### Deployment
- **Containerization**: Docker, Docker Compose
- **Development**: Local MongoDB + FastAPI dev server

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── models/          # Data models
│   │   ├── services/        # Business logic
│   │   ├── routes/          # API endpoints
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── core/            # Config & database
│   │   └── main.py          # FastAPI app
│   ├── data/
│   │   └── sample_data.py   # Sample questions
│   ├── requirements.txt
│   ├── Dockerfile
│   └── seed_db.py           # Database seeding
├── frontend/
│   ├── src/
│   │   ├── pages/           # Next.js pages
│   │   ├── components/      # React components
│   │   ├── utils/           # API client
│   │   ├── context/         # State management
│   │   └── styles/          # Global styles
│   ├── package.json
│   ├── tailwind.config.js
│   ├── next.config.js
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Getting Started

### Prerequisites
- Docker & Docker Compose (recommended)
- Or: Python 3.11+, Node.js 18+, MongoDB

### Option 1: Using Docker Compose (Recommended)

```bash
# Clone the repository
cd educational-platform

# Start all services
docker-compose up -d

# The services will be available at:
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
# MongoDB: localhost:27017
```

### Option 2: Local Setup

#### Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Seed database with sample questions
python seed_db.py

# Run the server
uvicorn app.main:app --reload
# Server will be at http://localhost:8000
```

#### Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Create .env.local file
cp .env.example .env.local

# Run development server
npm run dev
# App will be at http://localhost:3000
```

## API Endpoints

### Questions API
- `GET /api/v1/questions` - List all questions
- `GET /api/v1/questions/{id}` - Get question by ID
- `GET /api/v1/questions?subject=Physics&topic=Kinematics` - Filter questions
- `POST /api/v1/questions` - Create question (Admin)
- `PUT /api/v1/questions/{id}` - Update question (Admin)
- `DELETE /api/v1/questions/{id}` - Delete question (Admin)

### Tests API
- `POST /api/v1/tests/generate` - Generate dynamic test
- `POST /api/v1/tests/adaptive/{student_id}` - Generate adaptive test
- `GET /api/v1/tests/{id}` - Get test details
- `GET /api/v1/tests/{id}/questions` - Get test questions
- `POST /api/v1/tests/{id}/submit` - Submit test answers

### Analytics API
- `GET /api/v1/analytics/student/{student_id}` - Get student analytics
- `GET /api/v1/analytics/comparative` - Get comparative analytics
- `GET /api/v1/analytics/topics/difficulty` - Get topic difficulty analysis

## Database Schema

### Collections

#### Questions
```json
{
  "_id": ObjectId,
  "question": "...",
  "options": ["A", "B", "C", "D"],
  "correct_answer": "A",
  "subject": "Physics",
  "topic": "Kinematics",
  "difficulty": "Easy",
  "year": 2022,
  "exam": "JEE Mains",
  "explanation": "...",
  "solution_steps": ["step1", "step2"],
  "tags": ["mechanics", "motion"],
  "created_at": ISODate,
  "updated_at": ISODate
}
```

#### Tests
```json
{
  "_id": ObjectId,
  "title": "Mock Test 1",
  "description": "...",
  "questions": [ObjectId, ObjectId, ...],
  "subject": "Physics",
  "difficulty": "Medium",
  "exam": "JEE Mains",
  "duration_minutes": 180,
  "total_questions": 90,
  "created_at": ISODate,
  "is_published": true
}
```

#### Test Results
```json
{
  "_id": ObjectId,
  "student_id": ObjectId,
  "test_id": ObjectId,
  "answers": [
    {
      "question_id": ObjectId,
      "selected_answer": "B",
      "is_correct": true,
      "time_taken_seconds": 45
    }
  ],
  "score": 85.5,
  "accuracy": 85.5,
  "correct_answers": 77,
  "total_questions": 90,
  "created_at": ISODate
}
```

## Key Features Implementation

### 1. Dynamic Test Generation
```python
# Backend generates tests with smart filtering
test_service.generate_test(
    title="JEE Physics Test",
    num_questions=90,
    subject="Physics",
    difficulty="Hard",
    exam="JEE Mains"
)
```

### 2. Adaptive Testing
```python
# Generates test focused on weak topics
test_service.generate_adaptive_test(
    student_id="...",
    exam="JEE Mains"
)
```

### 3. Performance Analytics
```python
# Tracks student performance
analytics = analytics_service.calculate_student_analytics(student_id)
# Returns: weak_topics, strong_topics, performance_trends
```

## Development Guide

### Adding New Questions

1. Via API:
```bash
curl -X POST http://localhost:8000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "question": "...",
    "options": ["A", "B", "C", "D"],
    "correct_answer": "A",
    "subject": "Physics",
    "topic": "Kinematics",
    "difficulty": "Easy",
    "year": 2024,
    "exam": "JEE Mains"
  }'
```

2. Via CSV Upload (Admin Panel)
3. Via sample_data.py and seed_db.py

### Running Tests
```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

## Deployment

### Production Deployment
1. Set up MongoDB Atlas or managed MongoDB
2. Configure environment variables
3. Build Docker images
4. Deploy to cloud platform (AWS, GCP, Azure, etc.)

### Environment Variables
See `.env.example` files in backend and frontend directories.

## Contributing
1. Fork the repository
2. Create a feature branch
3. Commit changes
4. Push to the branch
5. Create a Pull Request

## License
MIT License

## Support
For issues and questions, please open an issue on GitHub.

## Future Enhancements
- [ ] Advanced recommendation algorithm
- [ ] Video explanations for questions
- [ ] Live doubts session with tutors
- [ ] Mobile app (React Native)
- [ ] Batch API for bulk uploads
- [ ] Advanced user authentication
- [ ] Payment integration for premium content
- [ ] Performance predictions
- [ ] Study group features
