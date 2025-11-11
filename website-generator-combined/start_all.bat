@echo off
ECHO Starting backend server...

REM Navigate to the backend directory
cd WordPress-Posting\website-generator-combined\backend

REM Activate virtual environment and start backend
call venv\Scripts\activate
start /B uvicorn main:app --host 0.0.0.0 --port 8000 --reload

ECHO Backend server started.

REM Navigate back to the project root and then to frontend
cd ..
cd frontend

ECHO Installing frontend dependencies (if not already installed)...
call npm install

ECHO Starting frontend development server...
call npm run dev

ECHO Frontend development server started.
ECHO Both frontend and backend are running.
