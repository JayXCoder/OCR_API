# Malaysia License Plate OCR API Documentation

## Overview

This is a FastAPI-based application for detecting and recognizing Malaysian license plates using EasyOCR and OpenCV. The application provides two modes of operation:

1. **Live Mode** (`/live`): Processes frames from a live video stream
2. **Static Mode** (`/static`): Processes static image files

## Features

- Real-time license plate detection using EasyOCR
- Automatic polygon drawing around detected license plates
- Confidence rate display
- Support for multiple image formats (JPG, PNG, HEIC)
- Advanced image preprocessing for better detection accuracy
- SOLID principles-based architecture

## Architecture

The application follows SOLID principles with a clean separation of concerns:

```
app/
├── main.py                 # FastAPI application entry point
├── models/                 # Data models (Pydantic schemas)
│   └── response_models.py
├── services/               # Business logic services
│   ├── detection_service.py      # License plate detection using EasyOCR
│   └── preprocessing_service.py  # Image preprocessing utilities
├── api/                    # API handlers
│   └── handlers.py
└── utils/                  # Utility functions
    └── image_utils.py      # Image format conversion utilities
```

### Service Responsibilities

- **DetectionService**: Handles license plate detection using EasyOCR
- **PreprocessingService**: Applies image preprocessing techniques (thresholding, contrast enhancement, etc.)
- **APIHandlers**: Manages API request handling and response formatting
- **ImageUtils**: Handles image format conversion and reading

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Clone or navigate to the project directory:
```bash
cd /path/to/Suhailah_FYP
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

**Note**: EasyOCR will download model files on first run. This may take a few minutes.

## Running the Application

### Development Mode

```bash
python run.py
```

Or using uvicorn directly:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at:
- API: `http://localhost:8000`
- Interactive API Docs: `http://localhost:8000/docs`
- Alternative Docs: `http://localhost:8000/redoc`

## API Endpoints

### 1. Root Endpoint

**GET** `/`

Returns basic API information and available endpoints.

**Response:**
```json
{
  "message": "Malaysia License Plate OCR API",
  "endpoints": {
    "/live": "POST - Process live video stream",
    "/static": "POST - Process static image",
    "/docs": "GET - API documentation"
  }
}
```

### 2. Static Image Processing

**POST** `/static`

Processes a static image file for license plate detection.

**Request:**
- Content-Type: `multipart/form-data`
- Body: Image file (JPG, PNG, or HEIC)

**Response:**
```json
{
  "number_plate": "ABC1234",
  "confidence_rate": 0.95
}
```

**Example using curl:**
```bash
curl -X POST "http://localhost:8000/static" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/image.jpg"
```

### 3. Live Video Stream Processing

**POST** `/live`

Processes a single frame from a live video stream.

**Request:**
- Content-Type: `multipart/form-data`
- Body: JPEG-encoded video frame

**Response:**
```json
{
  "number_plate": "XYZ5678",
  "confidence_rate": 0.87
}
```

### 4. Health Check

**GET** `/health`

Returns the health status of the API.

**Response:**
```json
{
  "status": "healthy"
}
```

## How It Works

### Image Preprocessing

The application applies several preprocessing techniques to enhance license plate detection:

1. **Grayscale Conversion**: Converts color images to grayscale
2. **Gaussian Blur**: Reduces noise in the image
3. **Adaptive Thresholding**: Enhances contrast for white text on black background
4. **Morphological Operations**: Cleans up the image
5. **Contrast Enhancement**: Uses CLAHE (Contrast Limited Adaptive Histogram Equalization)

### License Plate Detection

1. The preprocessing service enhances the image
2. Contour detection identifies potential license plate regions
3. Regions are filtered by aspect ratio (typical Malaysian plates: 2:1 to 5:1)
4. EasyOCR reads text from the detected region
5. Results are filtered and validated
6. The best result (highest confidence) is returned

### Polygon Drawing

When a license plate is detected:
- A green polygon is drawn around the detected region
- A confidence label is displayed near the polygon
- The polygon coordinates are based on EasyOCR's bounding box detection

## Response Format

All detection endpoints return a JSON response with the following structure:

```json
{
  "number_plate": "string",      // Detected license plate number (empty string if not detected)
  "confidence_rate": 0.0-1.0,     // Confidence rate from 0.0 to 1.0
  "annotated_image": "string"     // Base64-encoded JPEG image with polygon and labels (null if no detection)
}
```

### Annotated Image

The `annotated_image` field contains a data URI formatted string:
- Format: `data:image/jpeg;base64,{base64_string}`
- Contains the original image with:
  - **Green polygon** drawn around the detected license plate region
  - **Number plate label**: "Plate: {detected_number}"
  - **Confidence label**: "Confidence: {percentage}%"
- Can be used directly in HTML `<img>` tags or CSS `background-image`
- `null` if no license plate is detected or if encoding fails

See [Frontend Integration Guide](FRONTEND_INTEGRATION.md) for detailed examples on how to use this in your frontend application.

## Error Handling

The API returns appropriate HTTP status codes:

- `200 OK`: Successful detection
- `400 Bad Request`: Invalid file format or corrupted image
- `500 Internal Server Error`: Server-side processing error

Error responses include a detail message:
```json
{
  "detail": "Error message description"
}
```

## Testing

Use the provided test script to test the API:

```bash
python test_api.py
```

Or use curl commands as shown in the endpoint documentation above.

## Additional Documentation

- **[Setup Guide](SETUP.md)**: Detailed installation and setup instructions
- **[Laravel Integration Guide](LARAVEL_INTEGRATION.md)**: How to integrate with Laravel applications
- **[Frontend Integration Guide](FRONTEND_INTEGRATION.md)**: Complete guide for frontend integration with code examples
