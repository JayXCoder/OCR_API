# Malaysia License Plate OCR API - Setup Script for Windows (PowerShell)
# This script sets up the virtual environment and installs all dependencies

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Malaysia License Plate OCR API - Setup" -ForegroundColor Cyan
Write-Host "Windows PowerShell Version" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Function to print colored output
function Print-Success {
    param([string]$Message)
    Write-Host "✓ $Message" -ForegroundColor Green
}

function Print-Error {
    param([string]$Message)
    Write-Host "✗ $Message" -ForegroundColor Red
}

function Print-Info {
    param([string]$Message)
    Write-Host "ℹ $Message" -ForegroundColor Yellow
}

# Check if Python is installed
Write-Host "Checking Python installation..." -ForegroundColor White
try {
    $pythonVersion = python --version 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "Python not found"
    }
    Print-Success "Python found: $pythonVersion"
} catch {
    Print-Error "Python 3 is not installed or not in PATH."
    Write-Host "Please install Python 3.8 or higher from https://www.python.org/" -ForegroundColor Yellow
    Write-Host "Make sure to check 'Add Python to PATH' during installation." -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Check Python version
$versionMatch = $pythonVersion -match "Python (\d+)\.(\d+)"
if (-not $versionMatch) {
    Print-Error "Could not determine Python version"
    Read-Host "Press Enter to exit"
    exit 1
}

$majorVersion = [int]$matches[1]
$minorVersion = [int]$matches[2]

if ($majorVersion -lt 3 -or ($majorVersion -eq 3 -and $minorVersion -lt 8)) {
    Print-Error "Python 3.8 or higher is required. Found: $pythonVersion"
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if venv module is available
Write-Host ""
Write-Host "Checking venv module..." -ForegroundColor White
try {
    python -m venv --help | Out-Null
    if ($LASTEXITCODE -ne 0) {
        throw "venv not available"
    }
    Print-Success "venv module is available"
} catch {
    Print-Error "venv module is not available."
    Write-Host "Please reinstall Python 3.8 or higher with venv support." -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if virtual environment already exists
$venvName = "fyp"
if (Test-Path $venvName) {
    Print-Info "Virtual environment '$venvName' already exists."
    $recreate = Read-Host "Do you want to remove it and create a new one? (y/N)"
    if ($recreate -eq "y" -or $recreate -eq "Y") {
        Write-Host "Removing existing virtual environment..." -ForegroundColor Yellow
        Remove-Item -Recurse -Force $venvName
        Print-Success "Removed existing virtual environment"
    } else {
        Print-Info "Using existing virtual environment"
    }
}

# Create virtual environment if it doesn't exist
if (-not (Test-Path $venvName)) {
    Write-Host ""
    Write-Host "Creating virtual environment '$venvName'..." -ForegroundColor White
    python -m venv $venvName
    if ($LASTEXITCODE -ne 0) {
        Print-Error "Failed to create virtual environment"
        Read-Host "Press Enter to exit"
        exit 1
    }
    Print-Success "Virtual environment created: $venvName"
}

# Activate virtual environment
Write-Host ""
Write-Host "Activating virtual environment..." -ForegroundColor White
& "$venvName\Scripts\Activate.ps1"
if ($LASTEXITCODE -ne 0) {
    Print-Error "Failed to activate virtual environment"
    Write-Host "You may need to run: Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Upgrade pip
Write-Host ""
Write-Host "Upgrading pip..." -ForegroundColor White
python -m pip install --upgrade pip --quiet
if ($LASTEXITCODE -eq 0) {
    Print-Success "pip upgraded"
} else {
    Write-Host "[WARNING] Failed to upgrade pip, continuing anyway..." -ForegroundColor Yellow
}

# Check for system dependencies needed for pyheif (HEIC support)
Write-Host ""
Write-Host "Checking system dependencies for HEIC support..." -ForegroundColor White
Print-Info "On Windows, pyheif requires additional setup."
Print-Info "HEIC support may not work out of the box on Windows."
Print-Info "The application will work for JPG/PNG formats without HEIC support."
Write-Host ""

# Check if requirements.txt exists
if (-not (Test-Path "requirements.txt")) {
    Print-Error "requirements.txt not found in current directory"
    deactivate
    Read-Host "Press Enter to exit"
    exit 1
}

# Install requirements
Write-Host ""
Write-Host "Installing dependencies from requirements.txt..." -ForegroundColor White
Write-Host "This may take a few minutes..." -ForegroundColor Yellow
Write-Host ""

python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "[WARNING] Some dependencies failed to install" -ForegroundColor Yellow
    Print-Info "Attempting to install without pyheif (HEIC support)..."
    
    # Create a temporary requirements file without pyheif
    Get-Content requirements.txt | Where-Object { $_ -notmatch "^pyheif" } | Set-Content requirements_temp.txt
    
    # Try installing without pyheif
    python -m pip install -r requirements_temp.txt
    Remove-Item requirements_temp.txt
    
    Write-Host ""
    Print-Info "Installed dependencies without pyheif."
    Print-Info "HEIC format support will not be available."
    Print-Info "To enable HEIC support on Windows, additional setup may be required."
} else {
    Print-Success "All dependencies installed successfully"
}

# Check if pyheif was installed
try {
    python -c "import pyheif" 2>&1 | Out-Null
} catch {
    Write-Host ""
    Print-Info "Note: pyheif is not installed. HEIC support will not be available."
    Print-Info "The application will work for JPG/PNG formats."
}

# Print summary
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Print-Success "Virtual environment: $venvName"
Print-Success "Python version: $pythonVersion"
Print-Success "Dependencies installed"
Write-Host ""
Write-Host "To activate the virtual environment, run:" -ForegroundColor White
Write-Host "  .\$venvName\Scripts\Activate.ps1" -ForegroundColor Cyan
Write-Host ""
Write-Host "To run the application, use:" -ForegroundColor White
Write-Host "  python run.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "Or activate the venv and run:" -ForegroundColor White
Write-Host "  .\$venvName\Scripts\Activate.ps1; python run.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Read-Host "Press Enter to exit"

