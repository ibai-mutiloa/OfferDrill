#!/bin/bash
# OfferDrill Setup Script for macOS/Linux

echo ""
echo "=================================="
echo "OfferDrill MVP - Setup Script"
echo "=================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed"
    echo "Please install Python 3.9+ from https://www.python.org/"
    exit 1
fi

echo "[✓] Python found"
python3 --version

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo "[WARNING] PostgreSQL not found in PATH"
    echo "Please ensure PostgreSQL is installed"
    echo "macOS: brew install postgresql"
    echo "Linux: sudo apt-get install postgresql"
    echo ""
fi

# Create virtual environment
echo ""
echo "[1/5] Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate
echo "[✓] Virtual environment created"

# Install dependencies
echo ""
echo "[2/5] Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo "[✓] Dependencies installed"

# Copy .env file
echo ""
echo "[3/5] Setting up environment variables..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "[✓] Created .env file"
    echo "[!] IMPORTANT: Edit .env with your OpenAI API key and PostgreSQL credentials"
else
    echo "[✓] .env already exists"
fi

# Create database (optional)
echo ""
echo "[4/5] Database setup..."
echo "Press ENTER to skip database creation (if it exists), or type 'create':"
read -r dbchoice

if [ "$dbchoice" = "create" ]; then
    echo "Creating database 'offerdrill'..."
    createdb offerdrill
    echo "[✓] Database created"
else
    echo "[!] Skipping database creation"
fi

# Seed database
echo ""
echo "[5/5] Seeding interview questions..."
cd backend
python3 seed_db.py
cd ..
echo "[✓] Database seeded"

echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Edit .env with your credentials (especially OPENAI_API_KEY)"
echo "2. Make sure PostgreSQL is running"
echo "3. Run: source venv/bin/activate"
echo "4. Run: cd backend"
echo "5. Run: uvicorn main:app --reload"
echo "6. Open frontend/index.html in your browser"
echo ""
echo "Happy interviewing!"
