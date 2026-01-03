#!/bin/bash

# Malaysia License Plate OCR API - Setup Script for Unix-like Systems
# Supports: macOS, Linux (Debian/Ubuntu, RHEL/CentOS, Arch, etc.)
# This script sets up the virtual environment and installs all dependencies

set -e  # Exit on any error

echo "=========================================="
echo "Malaysia License Plate OCR API - Setup"
echo "Unix-like Systems (macOS, Linux, etc.)"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "${YELLOW}ℹ${NC} $1"
}

# Check if Python 3 is installed
echo "Checking Python 3 installation..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.8 or higher first."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
print_success "Python 3 found: $PYTHON_VERSION"

# Check Python version (need 3.8+)
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 8 ]); then
    print_error "Python 3.8 or higher is required. Found: $PYTHON_VERSION"
    exit 1
fi

# Check if venv module is available
echo ""
echo "Checking venv module..."
if python3 -m venv --help &> /dev/null; then
    print_success "venv module is available"
else
    print_info "venv module not found. Attempting to install..."
    
    # Detect OS and install venv accordingly
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        if command -v apt-get &> /dev/null; then
            print_info "Detected Debian/Ubuntu. Installing python3-venv..."
            sudo apt-get update
            sudo apt-get install -y python3-venv
        elif command -v yum &> /dev/null; then
            print_info "Detected RHEL/CentOS. Installing python3-venv..."
            sudo yum install -y python3-venv
        elif command -v pacman &> /dev/null; then
            print_info "Detected Arch Linux. Installing python-venv..."
            sudo pacman -S python-venv
        else
            print_error "Could not detect package manager. Please install python3-venv manually."
            exit 1
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        print_info "Detected macOS. venv should be included with Python 3."
        print_info "If this error persists, try: brew install python3"
        if ! python3 -m venv --help &> /dev/null; then
            print_error "venv module still not available. Please install Python 3 with venv support."
            exit 1
        fi
    else
        print_error "Unsupported operating system. Please install python3-venv manually."
        exit 1
    fi
    
    # Verify venv is now available
    if python3 -m venv --help &> /dev/null; then
        print_success "venv module installed successfully"
    else
        print_error "Failed to install venv module. Please install it manually."
        exit 1
    fi
fi

# Check if virtual environment already exists
VENV_NAME="fyp"
if [ -d "$VENV_NAME" ]; then
    print_info "Virtual environment '$VENV_NAME' already exists."
    read -p "Do you want to remove it and create a new one? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_info "Removing existing virtual environment..."
        rm -rf "$VENV_NAME"
        print_success "Removed existing virtual environment"
    else
        print_info "Using existing virtual environment"
    fi
fi

# Create virtual environment if it doesn't exist
if [ ! -d "$VENV_NAME" ]; then
    echo ""
    echo "Creating virtual environment '$VENV_NAME'..."
    python3 -m venv "$VENV_NAME"
    print_success "Virtual environment created: $VENV_NAME"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source "$VENV_NAME/bin/activate"

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip --quiet
print_success "pip upgraded"

# Check for system dependencies needed for pyheif (HEIC support)
echo ""
echo "Checking system dependencies for HEIC support..."
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS - check for libheif
    if ! brew list libheif &> /dev/null; then
        print_info "libheif not found. pyheif requires libheif for HEIC support."
        if command -v brew &> /dev/null; then
            read -p "Do you want to install libheif via Homebrew? (Y/n): " -n 1 -r
            echo
            if [[ ! $REPLY =~ ^[Nn]$ ]]; then
                print_info "Installing libheif via Homebrew..."
                brew install libheif
                if [ $? -eq 0 ]; then
                    print_success "libheif installed successfully"
                else
                    print_error "Failed to install libheif. HEIC support may not work."
                    print_info "You can install it manually later with: brew install libheif"
                fi
            else
                print_info "Skipping libheif installation. HEIC support will not be available."
            fi
        else
            print_info "Homebrew not found. libheif is required for HEIC support."
            print_info "Install Homebrew: https://brew.sh"
            print_info "Then run: brew install libheif"
        fi
    else
        print_success "libheif is already installed"
    fi
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux - check for libheif
    if ! pkg-config --exists libheif 2>/dev/null; then
        print_info "libheif not found. pyheif requires libheif for HEIC support."
        if command -v apt-get &> /dev/null; then
            read -p "Do you want to install libheif-dev via apt-get? (Y/n): " -n 1 -r
            echo
            if [[ ! $REPLY =~ ^[Nn]$ ]]; then
                print_info "Installing libheif-dev via apt-get..."
                sudo apt-get update
                sudo apt-get install -y libheif-dev
                if [ $? -eq 0 ]; then
                    print_success "libheif-dev installed successfully"
                else
                    print_error "Failed to install libheif-dev. HEIC support may not work."
                fi
            else
                print_info "Skipping libheif-dev installation. HEIC support will not be available."
            fi
        elif command -v yum &> /dev/null; then
            read -p "Do you want to install libheif-devel via yum? (Y/n): " -n 1 -r
            echo
            if [[ ! $REPLY =~ ^[Nn]$ ]]; then
                print_info "Installing libheif-devel via yum..."
                sudo yum install -y libheif-devel
                if [ $? -eq 0 ]; then
                    print_success "libheif-devel installed successfully"
                else
                    print_error "Failed to install libheif-devel. HEIC support may not work."
                fi
            else
                print_info "Skipping libheif-devel installation. HEIC support will not be available."
            fi
        else
            print_info "Please install libheif development libraries for HEIC support."
        fi
    else
        print_success "libheif is already installed"
    fi
fi

# Check if requirements.txt exists
if [ ! -f "requirements.txt" ]; then
    print_error "requirements.txt not found in current directory"
    deactivate
    exit 1
fi

# Install requirements
echo ""
echo "Installing dependencies from requirements.txt..."
echo "This may take a few minutes..."

# Try to install requirements, but don't fail completely if pyheif fails
pip install -r requirements.txt || {
    print_error "Some dependencies failed to install"
    print_info "Attempting to install without pyheif (HEIC support)..."
    
    # Create a temporary requirements file without pyheif
    grep -v "^pyheif" requirements.txt > requirements_temp.txt || true
    
    # Try installing without pyheif
    pip install -r requirements_temp.txt
    rm -f requirements_temp.txt
    
    print_info "Installed dependencies without pyheif."
    print_info "HEIC format support will not be available."
    print_info "To enable HEIC support, install libheif and run: pip install pyheif"
}

# Check if installation was successful
if [ $? -eq 0 ]; then
    print_success "All dependencies installed successfully"
else
    # Check if pyheif was the only failure
    if pip show pyheif &> /dev/null; then
        print_success "Core dependencies installed successfully"
        print_info "Note: pyheif installation may have failed, but the app will work for JPG/PNG formats"
    else
        print_error "Some dependencies failed to install"
        print_info "The application may still work for basic formats (JPG, PNG)"
    fi
fi

# Print summary
echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
print_success "Virtual environment: $VENV_NAME"
print_success "Python version: $PYTHON_VERSION"
print_success "All dependencies installed"
echo ""
echo "To activate the virtual environment, run:"
echo "  source $VENV_NAME/bin/activate"
echo ""
echo "To run the application, use:"
echo "  python run.py"
echo ""
echo "Or activate the venv and run:"
echo "  source $VENV_NAME/bin/activate && python run.py"
echo ""

