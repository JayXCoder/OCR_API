@echo off
REM Malaysia License Plate OCR API - Setup Script for Windows
REM This script sets up the virtual environment and installs all dependencies

setlocal enabledelayedexpansion

echo ==========================================
echo Malaysia License Plate OCR API - Setup
echo Windows Version
echo ==========================================
echo.

REM Check if Python is installed
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.8 or higher from https://www.python.org/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python found: %PYTHON_VERSION%

REM Check Python version (basic check for 3.x)
echo %PYTHON_VERSION% | findstr /R "^3\.[0-9]" >nul
if errorlevel 1 (
    echo [ERROR] Python 3.8 or higher is required. Found: %PYTHON_VERSION%
    pause
    exit /b 1
)

REM Check if venv module is available
echo.
echo Checking venv module...
python -m venv --help >nul 2>&1
if errorlevel 1 (
    echo [ERROR] venv module is not available.
    echo Please reinstall Python 3.8 or higher with venv support.
    pause
    exit /b 1
)
echo [OK] venv module is available

REM Check if virtual environment already exists
set VENV_NAME=fyp
if exist "%VENV_NAME%" (
    echo.
    echo Virtual environment '%VENV_NAME%' already exists.
    set /p RECREATE="Do you want to remove it and create a new one? (y/N): "
    if /i "!RECREATE!"=="y" (
        echo Removing existing virtual environment...
        rmdir /s /q "%VENV_NAME%"
        echo [OK] Removed existing virtual environment
    ) else (
        echo Using existing virtual environment
    )
)

REM Create virtual environment if it doesn't exist
if not exist "%VENV_NAME%" (
    echo.
    echo Creating virtual environment '%VENV_NAME%'...
    python -m venv "%VENV_NAME%"
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created: %VENV_NAME%
)

REM Activate virtual environment
echo.
echo Activating virtual environment...
call "%VENV_NAME%\Scripts\activate.bat"
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment
    pause
    exit /b 1
)

REM Upgrade pip
echo.
echo Upgrading pip...
python -m pip install --upgrade pip --quiet
if errorlevel 1 (
    echo [WARNING] Failed to upgrade pip, continuing anyway...
) else (
    echo [OK] pip upgraded
)

REM Check for system dependencies needed for pyheif (HEIC support)
echo.
echo Checking system dependencies for HEIC support...
echo [INFO] On Windows, pyheif requires additional setup.
echo [INFO] HEIC support may not work out of the box on Windows.
echo [INFO] The application will work for JPG/PNG formats without HEIC support.
echo.

REM Check if requirements.txt exists
if not exist "requirements.txt" (
    echo [ERROR] requirements.txt not found in current directory
    call deactivate
    pause
    exit /b 1
)

REM Install requirements
echo.
echo Installing dependencies from requirements.txt...
echo This may take a few minutes...
echo.

python -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [WARNING] Some dependencies failed to install
    echo [INFO] Attempting to install without pyheif (HEIC support)...
    
    REM Create a temporary requirements file without pyheif
    findstr /v "^pyheif" requirements.txt > requirements_temp.txt
    
    REM Try installing without pyheif
    python -m pip install -r requirements_temp.txt
    del requirements_temp.txt
    
    echo.
    echo [INFO] Installed dependencies without pyheif.
    echo [INFO] HEIC format support will not be available.
    echo [INFO] To enable HEIC support on Windows, additional setup may be required.
) else (
    echo [OK] All dependencies installed successfully
)

REM Check if pyheif was installed
python -c "import pyheif" >nul 2>&1
if errorlevel 1 (
    echo.
    echo [INFO] Note: pyheif is not installed. HEIC support will not be available.
    echo [INFO] The application will work for JPG/PNG formats.
)

REM Print summary
echo.
echo ==========================================
echo Setup Complete!
echo ==========================================
echo.
echo [OK] Virtual environment: %VENV_NAME%
echo [OK] Python version: %PYTHON_VERSION%
echo [OK] Dependencies installed
echo.
echo To activate the virtual environment, run:
echo   %VENV_NAME%\Scripts\activate.bat
echo.
echo To run the application, use:
echo   python run.py
echo.
echo Or activate the venv and run:
echo   %VENV_NAME%\Scripts\activate.bat ^&^& python run.py
echo.
echo ==========================================
pause

