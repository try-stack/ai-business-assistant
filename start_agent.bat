@echo off
echo Starting AI Customer Service Agent...
echo.

echo [1/3] Starting FastAPI Backend...
start "FastAPI Backend" cmd /k "cd /d "%~dp0" && .venv\Scripts\python.exe -m src.main"

timeout /t 3 /nobreak >nul

echo [2/3] Starting Streamlit Chat Interface...
start "Chat Interface" cmd /k "cd /d "%~dp0" && .venv\Scripts\streamlit.exe run src\ui\app.py --server.port 8501"

timeout /t 2 /nobreak >nul

echo [3/3] Starting Package Manager...
start "Package Manager" cmd /k "cd /d "%~dp0" && .venv\Scripts\streamlit.exe run src\ui\package_manager.py --server.port 8502"

echo.
echo ========================================
echo   AI Customer Service Agent Started!
echo ========================================
echo.
echo Services:
echo  - FastAPI Backend:     http://localhost:8000
echo  - Chat Interface:      http://localhost:8501  
echo  - Package Manager:     http://localhost:8502
echo  - API Documentation:   http://localhost:8000/docs
echo.
echo Press any key to exit...
pause >nul