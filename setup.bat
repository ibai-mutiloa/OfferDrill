@echo off
REM OfferDrill Setup Script for Windows
REM This script sets up the OfferDrill MVP environment

echo.
echo ===================================
echo OfferDrill MVP - Setup Script
echo ===================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.9+ from https://www.python.org/
    exit /b 1
)

echo [✓] Python found
python --version

REM Check if PostgreSQL is installed
psql --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] PostgreSQL not found in PATH
    echo Please ensure PostgreSQL is installed and 'psql' is in your PATH
    echo Visit: https://www.postgresql.org/download/windows/
    echo.
)

REM Create virtual environment
echo.
echo [1/5] Creating Python virtual environment...
python -m venv venv
call venv\Scripts\activate.bat
echo [✓] Virtual environment created

REM Install dependencies
echo.
echo [2/5] Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt
echo [✓] Dependencies installed

REM Copy .env file
echo.
echo [3/5] Setting up environment variables...
if not exist .env (
    copy .env.example .env
    echo [✓] Created .env file
    echo [!] IMPORTANT: Edit .env with your OpenAI API key and PostgreSQL credentials
) else (
    echo [✓] .env already exists
)

REM Create database (optional)
echo.
echo [4/5] Database setup...
echo Press ENTER to skip database creation (if it exists), or enter 'create' to create:
set /p dbchoice=

if "%dbchoice%"=="create" (
    echo Creating database 'offerdrill'...
    psql -U postgres -c "CREATE DATABASE offerdrill;"
    echo [✓] Database created
) else (
    echo [!] Skipping database creation
)

REM Seed database
echo.
echo [5/5] Seeding interview questions...
cd backend
python seed_db.py
cd ..
echo [✓] Database seeded

echo.
echo ===================================
echo Setup Complete!
echo ===================================
echo.
echo Next steps:
echo 1. Edit .env with your credentials (especially OPENAI_API_KEY)
echo 2. Make sure PostgreSQL is running
echo 3. Run: cd backend
echo 4. Run: uvicorn main:app --reload
echo 5. Open frontend/index.html in your browser
echo.
echo Happy interviewing!
