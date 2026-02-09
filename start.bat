@echo off
echo ========================================
echo AegisAI Authentication Service
echo ========================================
echo.
echo Starting server on http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.
py -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
