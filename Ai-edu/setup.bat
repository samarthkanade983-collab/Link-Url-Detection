@echo off
REM Quick setup script for local development (Windows)

echo.
echo 🚀 Setting up Educational Platform...

REM Backend setup
echo.
echo 📦 Setting up Backend...
cd backend

if not exist "venv" (
    python -m venv venv
)

call venv\Scripts\activate.bat

pip install -r requirements.txt

if not exist ".env" (
    copy .env.example .env
)

echo ✓ Backend setup complete

REM Frontend setup
echo.
echo 📦 Setting up Frontend...
cd ..\frontend

call npm install

if not exist ".env.local" (
    copy .env.example .env.local
)

echo ✓ Frontend setup complete

echo.
echo ✓✓✓ Setup complete! ✓✓✓
echo.
echo Start development servers:
echo   Backend:  cd backend ^&^& python run.py
echo   Frontend: cd frontend ^&^& npm run dev
echo.
echo Or use Docker Compose: docker-compose up -d
