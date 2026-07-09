#!/bin/bash
# Quick setup script for local development

echo "🚀 Setting up Educational Platform..."

# Backend setup
echo ""
echo "📦 Setting up Backend..."
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    python -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file if not exists
if [ ! -f ".env" ]; then
    cp .env.example .env
fi

echo "✓ Backend setup complete"

# Frontend setup
echo ""
echo "📦 Setting up Frontend..."
cd ../frontend

# Install dependencies
npm install

# Create .env.local if not exists
if [ ! -f ".env.local" ]; then
    cp .env.example .env.local
fi

echo "✓ Frontend setup complete"

echo ""
echo "✓✓✓ Setup complete! ✓✓✓"
echo ""
echo "Start development servers:"
echo "  Backend:  cd backend && python run.py"
echo "  Frontend: cd frontend && npm run dev"
echo ""
echo "Or use Docker Compose: docker-compose up -d"
