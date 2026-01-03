# Malaysia License Plate OCR API

A FastAPI-based application for detecting and recognizing Malaysian license plates using EasyOCR and OpenCV.

## 🛠️ Built With

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/EasyOCR-FF6B6B?style=for-the-badge&logo=python&logoColor=white" alt="EasyOCR" />
  <img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV" />
  <img src="https://img.shields.io/badge/AI-Machine%20Learning-FF6B6B?style=for-the-badge&logo=tensorflow&logoColor=white" alt="AI/ML" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white" alt="NumPy" />
  <img src="https://img.shields.io/badge/Pillow-8F00FF?style=flat-square&logo=pillow&logoColor=white" alt="Pillow" />
  <img src="https://img.shields.io/badge/Pydantic-E92063?style=flat-square&logo=pydantic&logoColor=white" alt="Pydantic" />
  <img src="https://img.shields.io/badge/Uvicorn-5E9CA0?style=flat-square&logo=uvicorn&logoColor=white" alt="Uvicorn" />
</p>

## Features

- 🚗 Real-time license plate detection
- 📸 Static image processing
- 🎥 Live video frame processing
- 🎯 Automatic polygon drawing around detected plates
- 📊 Confidence rate display
- 🖼️ Support for multiple formats (JPG, PNG, HEIC)
- 🔧 Advanced image preprocessing
- 🏗️ SOLID principles-based architecture

## Quick Start

### Automated Setup (Recommended)

Run the appropriate setup script for your operating system:

#### macOS / Linux (Unix-like Systems)

```bash
cd /path/to/Suhailah_FYP

# Option 1: Use the general setup script (auto-detects OS)
./setup.sh

# Option 2: Use the Unix-specific script
./setup-unix.sh
```

#### Windows

**Option 1: Using PowerShell (Recommended)**
```powershell
cd C:\path\to\Suhailah_FYP
.\setup-windows.ps1
```

**Option 2: Using Command Prompt (Batch)**
```cmd
cd C:\path\to\Suhailah_FYP
setup-windows.bat
```

**Note**: If you get an execution policy error in PowerShell, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### What the scripts do:
- Check if Python 3.8+ is installed
- Check if venv module is available (install if needed)
- Create a virtual environment named `fyp`
- Install system dependencies (libheif for HEIC support on macOS/Linux)
- Install all dependencies from `requirements.txt`

#### After setup, activate the virtual environment:

**macOS/Linux:**
```bash
source fyp/bin/activate
```

**Windows (PowerShell):**
```powershell
.\fyp\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
fyp\Scripts\activate.bat
```

### Manual Installation

1. Clone the repository:
```bash
cd /path/to/Suhailah_FYP
```

2. Create and activate virtual environment:
```bash
python -m venv fyp
source fyp/bin/activate  # On Windows: fyp\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

**Note**: EasyOCR will download model files on first run (may take a few minutes).

### Running the Application

Make sure the virtual environment is activated:
```bash
source fyp/bin/activate  # If using setup.sh
```

Then run:
```bash
python run.py
```

The API will be available at:
- API: `http://localhost:8000`
- Interactive Docs: `http://localhost:8000/docs`
- Alternative Docs: `http://localhost:8000/redoc`

## API Endpoints

### POST `/static`
Process a static image file (JPG, PNG, HEIC)

**Request:**
```bash
curl -X POST "http://localhost:8000/static" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@image.jpg"
```

**Response:**
```json
{
  "number_plate": "ABC1234",
  "confidence_rate": 0.95,
  "annotated_image": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
}
```

**Note**: The `annotated_image` field contains a base64-encoded JPEG image with:
- Green polygon drawn around detected license plate
- Label showing the detected number plate
- Label showing confidence rate

### POST `/live`
Process a frame from live video stream

**Request:**
```bash
curl -X POST "http://localhost:8000/live" \
  -H "Content-Type: multipart/form-data" \
  -F "frame=@frame.jpg"
```

**Response:**
```json
{
  "number_plate": "XYZ5678",
  "confidence_rate": 0.87,
  "annotated_image": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
}
```

**Note**: The `annotated_image` field contains a base64-encoded JPEG image with visualization of the detection.

## Project Structure

```
Suhailah_FYP/
├── app/
│   ├── main.py                 # FastAPI application
│   ├── models/                 # Data models
│   │   └── response_models.py
│   ├── services/               # Business logic
│   │   ├── detection_service.py
│   │   └── preprocessing_service.py
│   ├── api/                    # API handlers
│   │   └── handlers.py
│   └── utils/                  # Utilities
│       └── image_utils.py
├── docs/                       # Documentation
│   ├── README.md
│   └── LARAVEL_INTEGRATION.md
├── requirements.txt
├── run.py
├── setup.sh              # Automated setup script (cross-platform)
├── setup-unix.sh         # Unix-like systems setup script (macOS, Linux)
├── setup-windows.bat     # Windows setup script (Command Prompt)
├── setup-windows.ps1     # Windows setup script (PowerShell)
└── README.md
```

## Documentation

Comprehensive documentation is available in the `docs/` folder:

- **[API Documentation](docs/README.md)**: Complete API documentation
- **[Laravel Integration Guide](docs/LARAVEL_INTEGRATION.md)**: How to integrate with Laravel
- **[Frontend Integration Guide](docs/FRONTEND_INTEGRATION.md)**: How to integrate with frontend applications and display annotated images

## How It Works

1. **Image Preprocessing**: Applies thresholding, contrast enhancement, and noise reduction
2. **Region Detection**: Identifies potential license plate regions using contour detection
3. **OCR Processing**: Uses EasyOCR to extract text from detected regions
4. **Result Filtering**: Validates and filters results based on Malaysian license plate patterns
5. **Visualization**: Draws polygons and confidence labels on detected plates

## Technologies Used

### Core Technologies

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=flat-square&logo=fastapi&logoColor=white)
![EasyOCR](https://img.shields.io/badge/EasyOCR-FF6B6B?style=flat-square&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=flat-square&logo=opencv&logoColor=white)
![AI/ML](https://img.shields.io/badge/AI-Machine%20Learning-FF6B6B?style=flat-square&logo=tensorflow&logoColor=white)

### Supporting Libraries

![NumPy](https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white)
![Pillow](https://img.shields.io/badge/Pillow-8F00FF?style=flat-square&logo=pillow&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=flat-square&logo=pydantic&logoColor=white)
![Uvicorn](https://img.shields.io/badge/Uvicorn-5E9CA0?style=flat-square&logo=uvicorn&logoColor=white)
![PyHEIF](https://img.shields.io/badge/PyHEIF-HEIC%20Support-FF6B6B?style=flat-square&logo=python&logoColor=white)

### Technology Stack Overview

- **FastAPI**: Modern, fast web framework for building APIs
- **EasyOCR**: State-of-the-art OCR engine for text recognition
- **OpenCV**: Powerful library for image processing and computer vision
- **Pydantic**: Data validation using Python type annotations
- **NumPy**: Fundamental package for numerical computing
- **Pillow**: Python Imaging Library for image manipulation
- **PyHEIF**: HEIC/HEIF image format support

## Requirements

- Python 3.8+
- pip package manager

## License

This project is created for academic purposes (FYP - Final Year Project).

## Support

For issues or questions, please refer to the documentation in the `docs/` folder.
