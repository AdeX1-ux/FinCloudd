@echo off
echo ========================================
echo FinCloud Startup Script
echo ========================================
echo.

echo Step 1: Checking Docker Desktop...
docker ps >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Docker Desktop is not running!
    echo Please start Docker Desktop and try again.
    pause
    exit /b 1
)

echo Docker is running!
echo.

echo Step 2: Starting infrastructure services...
docker-compose up -d
if %ERRORLEVEL% NEQ 0 (
    echo Failed to start infrastructure services
    pause
    exit /b 1
)

echo Waiting for services to be ready...
timeout /t 10 /nobreak >nul

echo.
echo Step 3: Setting up Python backend...
cd backend

if not exist venv (
    echo Creating Python virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo Step 4: Setting up frontend...
cd ..\frontend

if not exist node_modules (
    echo Installing Node.js dependencies...
    call npm install
)

cd ..

echo.
echo ========================================
echo FinCloud is ready!
echo ========================================
echo.
echo To start the services, run these commands in separate terminals:
echo.
echo Terminal 1 - Backend API:
echo   cd backend
echo   venv\Scripts\activate
echo   uvicorn app.main:app --reload
echo.
echo Terminal 2 - Frontend:
echo   cd frontend
echo   npm run dev
echo.
echo Terminal 3 - Celery Worker:
echo   cd backend
echo   venv\Scripts\activate
echo   celery -A app.celery_app worker --loglevel=info
echo.
echo Access points:
echo   - Frontend: http://localhost:3000
echo   - Backend API: http://localhost:8000
echo   - API Docs: http://localhost:8000/api/docs
echo   - MinIO Console: http://localhost:9001
echo.
pause

