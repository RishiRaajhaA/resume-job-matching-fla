@echo off
echo =========================================
echo  Resume-Job Matching Web Interface
echo =========================================
echo.

echo Checking Python installation...

REM Try different Python commands
where python >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo Found: python
    set PYTHON_CMD=python
    goto :install_deps
)

where python3 >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo Found: python3
    set PYTHON_CMD=python3
    goto :install_deps
)

where py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo Found: py
    set PYTHON_CMD=py
    goto :install_deps
)

echo ERROR: Python not found in PATH!
echo.
echo Please install Python from: https://www.python.org/downloads/
echo OR run Python directly from your IDE (VS Code, PyCharm, etc.)
echo.
echo Alternative: Open VS Code and run:
echo   cd web
echo   python app.py
echo.
pause
exit /b 1

:install_deps
echo Installing Flask dependencies...
%PYTHON_CMD% -m pip install flask werkzeug

echo.
echo Starting web server...
echo Navigate to: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

cd /d "%~dp0web"
%PYTHON_CMD% app.py

pause