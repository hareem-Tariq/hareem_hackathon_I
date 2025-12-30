@echo off
echo ========================================
echo Starting RAG Chatbot Backend Server
echo ========================================
echo.

cd /d "%~dp0"
call .venv\Scripts\activate.bat

echo Activating virtual environment...
echo.

cd backend
echo Starting server on http://localhost:8000
echo Press CTRL+C to stop the server
echo.
echo ========================================
echo.

python run_server.py

pause
