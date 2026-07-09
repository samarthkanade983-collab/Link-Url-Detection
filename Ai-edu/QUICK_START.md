# Quick Start Guide

## Installation & Setup

### Prerequisites
- Python 3.11+
- Node.js 18+
- MongoDB 5.0+
- Git

### Quick Setup (Recommended - Docker)

```bash
# Clone repository
cd educational-platform

# Start all services with Docker
docker-compose up -d

# Services will be available at:
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
# MongoDB: localhost:27017
```

### Local Setup

#### Step 1: Backend Setup (Windows)
```cmd
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env

# Seed database with sample questions
python seed_db.py

# Start server
python run.py
```

#### Step 2: Backend Setup (Mac/Linux)
```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Seed database with sample questions
python seed_db.py

# Start server
python run.py
```

#### Step 3: Frontend Setup (Windows)
```cmd
cd frontend

# Install dependencies
npm install

# Create environment file
copy .env.example .env.local

# Start development server
npm run dev
```

#### Step 4: Frontend Setup (Mac/Linux)
```bash
cd frontend

# Install dependencies
npm install

# Create environment file
cp .env.example .env.local

# Start development server
npm run dev
```

### Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs (Swagger UI)
- **MongoDB**: localhost:27017

## Common Commands

### Backend
```bash
# Run server with auto-reload
python run.py

# Install all dependencies
pip install -r requirements.txt

# Seed database with sample data
python seed_db.py

# Import questions from CSV
python import_questions.py path/to/questions.csv

# Run in production (using gunicorn)
gunicorn app.main:app -w 4
```

### Frontend
```bash
# Development server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Lint code
npm run lint
```

## API Usage Examples

### Create a Question
```bash
curl -X POST http://localhost:8000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the capital of India?",
    "options": ["Delhi", "Mumbai", "Bangalore", "Chennai"],
    "correct_answer": "Delhi",
    "subject": "Geography",
    "topic": "Indian Geography",
    "difficulty": "Easy",
    "year": 2024,
    "exam": "School",
    "explanation": "Delhi is the capital of India."
  }'
```

### Get All Questions
```bash
curl http://localhost:8000/api/v1/questions
```

### Filter Questions
```bash
curl "http://localhost:8000/api/v1/questions?subject=Physics&difficulty=Medium"
```

### Generate a Test
```bash
curl -X POST http://localhost:8000/api/v1/tests/generate \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Physics Mock Test",
    "description": "Full physics test",
    "num_questions": 50,
    "subject": "Physics",
    "difficulty": "Medium",
    "exam": "JEE Mains"
  }'
```

### Submit Test Answers
```bash
curl -X POST http://localhost:8000/api/v1/tests/TEST_ID/submit \
  -H "Content-Type: application/json" \
  -d '{
    "test_id": "TEST_ID",
    "answers": [
      {
        "question_id": "QUESTION_ID",
        "selected_answer": "A",
        "time_taken_seconds": 45
      }
    ]
  }'
```

### Get Student Analytics
```bash
curl http://localhost:8000/api/v1/analytics/student/STUDENT_ID
```

## Importing Questions from CSV

### CSV Format
Create a file `questions.csv` with the following structure:
```csv
question,options,correct_answer,subject,topic,difficulty,year,exam,explanation,solution_steps,tags
"What is 2+2?","3|4|5|6","4","Math","Arithmetic","Easy",2024,"JEE Mains","Simple addition","Add numbers","basic"
```

### Import Command
```bash
python import_questions.py questions.csv
```

## Troubleshooting

### MongoDB Connection Error
```
Error: Failed to connect to MongoDB

Solution:
1. Ensure MongoDB is running
2. Check MONGODB_URL in .env file
3. Verify connection string format
```

### Port Already in Use
```
Error: Address already in use (port 8000/3000)

Solution:
# Windows - Kill process on port
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Mac/Linux
lsof -i :8000
kill -9 <PID>
```

### Missing Dependencies
```
Error: ModuleNotFoundError

Solution:
# Backend
pip install -r requirements.txt

# Frontend
npm install
```

### Build Errors
```
# Clear cache and rebuild
rm -rf .next node_modules
npm install
npm run build
```

## Database Management

### Backup Database
```bash
# Full database dump
mongodump --uri="mongodb://localhost:27017/education_platform" -o ./backup
```

### Restore Database
```bash
# Restore from backup
mongorestore --uri="mongodb://localhost:27017/education_platform" ./backup
```

### Reset Database
```bash
# Warning: This deletes all data
python -c "from app.core.database import Database; db = Database.get_database(); db.drop_database('education_platform')"
```

## Production Deployment

### Docker Build & Push
```bash
# Build images
docker build -t edu-platform-backend:latest ./backend
docker build -t edu-platform-frontend:latest ./frontend

# Push to registry
docker tag edu-platform-backend:latest your-registry/edu-platform-backend:latest
docker push your-registry/edu-platform-backend:latest
```

### Environment Variables for Production
```
MONGODB_URL=mongodb+srv://user:password@cluster.mongodb.net/education_platform
DEBUG=False
SECRET_KEY=your-long-random-secret-key
ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

## Next Steps

1. **Add More Questions**: Use CSV import or API to add 1000+ questions
2. **Customize Frontend**: Modify components in `frontend/src/components/`
3. **Add Authentication**: Implement JWT authentication
4. **Deploy**: Deploy to AWS, GCP, Azure, or Heroku
5. **Monitor**: Set up monitoring and logging

## Support & Resources

- **API Documentation**: http://localhost:8000/docs
- **Project GitHub**: https://github.com/yourusername/educational-platform
- **Report Issues**: Create an issue on GitHub
- **Questions**: Check FAQ in README.md

