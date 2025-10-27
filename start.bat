@echo off
echo 🚀 Starting Object Detection Microservice
echo ==========================================

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not running. Please start Docker first.
    pause
    exit /b 1
)

REM Create necessary directories
echo 📁 Creating directories...
if not exist uploads mkdir uploads
if not exist outputs mkdir outputs

REM Build and start services
echo 🔨 Building and starting services...
docker-compose up --build -d

REM Wait for services to be ready
echo ⏳ Waiting for services to start...
timeout /t 10 /nobreak >nul

REM Check service health
echo 🔍 Checking service health...

REM Check AI Backend
curl -s http://localhost:5000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ AI Backend is running on http://localhost:5000
) else (
    echo ❌ AI Backend is not responding
)

REM Check UI Backend
curl -s http://localhost:8000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ UI Backend is running on http://localhost:8000
) else (
    echo ❌ UI Backend is not responding
)

echo.
echo 🌐 Access the application at: http://localhost:8000
echo 📚 API documentation available at: http://localhost:5000/health
echo.
echo To stop the services, run: docker-compose down
echo To view logs, run: docker-compose logs -f
pause