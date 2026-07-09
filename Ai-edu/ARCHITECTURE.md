# Architecture & Design

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React/Next.js)                 │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Pages: Dashboard, Tests, Analytics, Questions       │   │
│  │ Components: Layout, Card, Button, Loading           │   │
│  │ State: Zustand (Auth, Tests)                        │   │
│  │ API Client: Axios                                   │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              ↕
                        HTTP/REST API
                              ↕
┌─────────────────────────────────────────────────────────────┐
│                   Backend (FastAPI/Python)                   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Routes: Questions, Tests, Analytics, Admin          │   │
│  │ Services: QuestionService, TestService,             │   │
│  │           AnalyticsService                          │   │
│  │ Models: Question, Test, Student, Result             │   │
│  │ Database: MongoDB with PyMongo                      │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────┐
│                   Database (MongoDB)                         │
│  Collections: questions, tests, students, test_results      │
│               users, topics, analytics                       │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow

### Test Generation Flow
```
User Request
    ↓
Frontend (Choose filters)
    ↓
API Call (/tests/generate)
    ↓
TestGenerationService
    ├─ Query questions by filters
    ├─ Select random questions
    ├─ Create test document
    └─ Return test_id
    ↓
Frontend receives test_id
    ↓
User takes test
```

### Test Submission Flow
```
User Submits Answers
    ↓
Frontend collects answers
    ↓
API Call (/tests/{id}/submit)
    ↓
Backend validates answers
    ├─ Compare with correct answers
    ├─ Calculate score
    ├─ Calculate accuracy by topic
    └─ Store test result
    ↓
Calculate student analytics
    ├─ Update weak topics
    ├─ Update strong topics
    └─ Update average score
    ↓
Return results to frontend
```

### Analytics Flow
```
User requests analytics
    ↓
API Call (/analytics/student/{id})
    ↓
AnalyticsService
    ├─ Fetch all test results
    ├─ Calculate subject performance
    ├─ Calculate topic performance
    ├─ Identify weak/strong topics
    ├─ Generate performance trends
    └─ Update student record
    ↓
Return analytics dashboard
```

## Database Schema

### Questions Collection
```json
{
  "_id": ObjectId,
  "question": "String",
  "options": ["String", "String", "String", "String"],
  "correct_answer": "String",
  "subject": "String (Physics|Chemistry|Math|Biology)",
  "topic": "String",
  "difficulty": "String (Easy|Medium|Hard)",
  "year": Integer,
  "exam": "String (JEE Mains|JEE Advanced|NEET|School)",
  "explanation": "String",
  "solution_steps": ["String"],
  "tags": ["String"],
  "created_at": ISODate,
  "updated_at": ISODate
}

Indexes:
- { subject: 1, topic: 1, difficulty: 1 }
- { exam: 1, year: 1 }
```

### Tests Collection
```json
{
  "_id": ObjectId,
  "title": "String",
  "description": "String",
  "questions": [ObjectId, ObjectId, ...],
  "subject": "String",
  "difficulty": "String",
  "exam": "String",
  "duration_minutes": Integer,
  "total_questions": Integer,
  "created_at": ISODate,
  "updated_at": ISODate,
  "is_published": Boolean
}
```

### Test Results Collection
```json
{
  "_id": ObjectId,
  "student_id": ObjectId,
  "test_id": ObjectId,
  "answers": [
    {
      "question_id": ObjectId,
      "selected_answer": "String",
      "is_correct": Boolean,
      "time_taken_seconds": Integer
    }
  ],
  "score": Float,
  "accuracy": Float,
  "correct_answers": Integer,
  "total_questions": Integer,
  "created_at": ISODate,
  "subject_scores": {
    "Physics": Float,
    "Chemistry": Float,
    ...
  }
}

Indexes:
- { student_id: 1, test_id: 1 }
```

### Students Collection
```json
{
  "_id": ObjectId,
  "name": "String",
  "email": "String",
  "password_hash": "String",
  "target_exam": "String",
  "class_level": Integer,
  "role": "String (student|teacher|admin)",
  "created_at": ISODate,
  "total_tests_taken": Integer,
  "average_score": Float,
  "weak_topics": ["String"],
  "strong_topics": ["String"]
}

Indexes:
- { email: 1 } (unique)
```

## API Endpoints

### Questions Management
- `GET /api/v1/questions` - List questions with pagination
- `GET /api/v1/questions?subject=Physics&topic=Kinematics` - Filter questions
- `POST /api/v1/questions` - Create question
- `PUT /api/v1/questions/{id}` - Update question
- `DELETE /api/v1/questions/{id}` - Delete question
- `GET /api/v1/questions/topics/{subject}` - Get topics for subject

### Test Management
- `POST /api/v1/tests/generate` - Generate dynamic test
- `POST /api/v1/tests/adaptive/{student_id}` - Generate adaptive test
- `GET /api/v1/tests/{id}` - Get test details
- `GET /api/v1/tests/{id}/questions` - Get test questions
- `POST /api/v1/tests/{id}/submit` - Submit test answers

### Analytics
- `GET /api/v1/analytics/student/{id}` - Get student analytics
- `GET /api/v1/analytics/comparative` - Get comparative analytics
- `GET /api/v1/analytics/topics/difficulty` - Get topic difficulty

### Admin
- `POST /api/v1/admin/questions/import-csv` - Import questions from CSV
- `GET /api/v1/admin/stats` - Get platform statistics
- `DELETE /api/v1/admin/questions/{id}` - Delete question
- `POST /api/v1/admin/backup` - Create database backup

## Design Patterns

### Service Layer Pattern
- Services handle business logic
- Controllers/Routes handle HTTP
- Models represent data entities

### Repository Pattern
- QuestionService encapsulates question operations
- TestService manages test generation
- AnalyticsService handles analytics

### Factory Pattern
- Test generation uses random selection
- Adaptive tests use filtered selection

### Observer Pattern
- Test submission updates student analytics
- Performance changes trigger recommendations

## Scalability Considerations

### Database
- Use MongoDB sharding for large datasets
- Create indexes on frequently queried fields
- Archive old test results

### Backend
- Use connection pooling for MongoDB
- Implement caching for frequently accessed data
- Use message queues for async operations

### Frontend
- Implement code splitting with Next.js
- Use image optimization
- Implement virtual scrolling for large lists

## Security

- Validate all user inputs
- Use JWT for authentication
- Hash passwords using passlib
- Implement rate limiting on APIs
- Use CORS to restrict origins
- Sanitize CSV imports

