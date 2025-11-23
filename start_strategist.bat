@echo off
title Strategist.AI Launcher
echo ===================================================
echo       Strategist.AI v3.0 - Race Engineer
echo ===================================================
echo.
echo [1/4] Checking environment...
echo.

:: Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    pause
    exit /b
)

:: Check for Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js is not installed or not in PATH.
    pause
    exit /b
)

echo [2/4] Starting Backend Services...
echo.

:: Start Telemetry Listener (Core Logic)
start "Strategist.AI Core (Telemetry Listener)" cmd /k "python telemetry_listener.py"

:: Start FastAPI Server (WebSocket)
start "Strategist.AI API (WebSocket Server)" cmd /k "uvicorn api.main:app --host 127.0.0.1 --port 8000"

echo [3/4] Starting Frontend Dashboard...
echo.

:: Start React Frontend
cd pit-wall-ui
start "Strategist.AI Dashboard" cmd /k "npm run dev"
cd ..

echo [4/4] Launching Browser...
echo.

:: Wait a moment for servers to spin up
timeout /t 5 /nobreak >nul

:: Open Browser
start http://localhost:5174

echo ===================================================
echo       System Started Successfully! 🚀
echo ===================================================
echo.
echo Keep this window open to monitor status.
echo Close the individual windows to stop services.
pause
