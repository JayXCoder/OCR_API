# Architecture Documentation

## SOLID Principles Implementation

This application follows SOLID principles to ensure maintainable, scalable, and testable code.

### 1. Single Responsibility Principle (SRP)

Each class has a single, well-defined responsibility:

- **`DetectionService`**: Responsible only for license plate detection using EasyOCR
- **`PreprocessingService`**: Responsible only for image preprocessing operations
- **`APIHandlers`**: Responsible only for handling HTTP requests and responses
- **`ImageUtils`**: Responsible only for image format conversion and reading
- **`LicensePlateResponse`**: Responsible only for data validation and serialization

### 2. Open/Closed Principle (OCP)

The architecture allows extension without modification:

- New preprocessing techniques can be added to `PreprocessingService` without changing existing methods
- New detection algorithms can be added by extending `DetectionService`
- New image formats can be supported by extending `ImageUtils`
- New endpoints can be added without modifying existing handlers

### 3. Liskov Substitution Principle (LSP)

While not directly applicable in this implementation, the design ensures that:
- Service classes can be replaced with alternative implementations
- Response models maintain consistent interfaces

### 4. Interface Segregation Principle (ISP)

Services are focused and don't force clients to depend on methods they don't use:
- `PreprocessingService` provides static methods for specific preprocessing tasks
- `DetectionService` provides focused methods for detection operations
- `APIHandlers` separates concerns for static and live processing

### 5. Dependency Inversion Principle (DIP)

High-level modules depend on abstractions:
- `APIHandlers` depends on `DetectionService` abstraction
- `DetectionService` depends on `PreprocessingService` abstraction
- Services use dependency injection patterns

## Project Structure

```
Suhailah_FYP/
├── app/
│   ├── __init__.py
│   ├── main.py                    # Application entry point
│   │
│   ├── models/                    # Data Models Layer
│   │   ├── __init__.py
│   │   └── response_models.py     # Pydantic models for API responses
│   │
│   ├── services/                   # Business Logic Layer
│   │   ├── __init__.py
│   │   ├── detection_service.py   # License plate detection logic
│   │   └── preprocessing_service.py # Image preprocessing logic
│   │
│   ├── api/                        # API Layer
│   │   ├── __init__.py
│   │   └── handlers.py            # Request/response handlers
│   │
│   └── utils/                      # Utility Layer
│       ├── __init__.py
│       └── image_utils.py         # Image format utilities
│
├── docs/                           # Documentation
│   ├── README.md                   # API documentation
│   ├── SETUP.md                    # Setup guide
│   ├── LARAVEL_INTEGRATION.md     # Laravel integration guide
│   └── ARCHITECTURE.md            # This file
│
├── requirements.txt                # Python dependencies
├── run.py                          # Application runner
├── test_api.py                     # Test script
└── README.md                       # Project overview
```

## Layer Responsibilities

### 1. Models Layer (`app/models/`)
- **Purpose**: Define data structures and validation
- **Responsibilities**:
  - Pydantic models for request/response validation
  - Data serialization/deserialization
  - Type safety

### 2. Services Layer (`app/services/`)
- **Purpose**: Core business logic
- **Responsibilities**:
  - License plate detection algorithms
  - Image preprocessing operations
  - OCR processing
  - Result filtering and validation

### 3. API Layer (`app/api/`)
- **Purpose**: HTTP request handling
- **Responsibilities**:
  - Request validation
  - Response formatting
  - Error handling
  - File upload handling

### 4. Utils Layer (`app/utils/`)
- **Purpose**: Reusable utility functions
- **Responsibilities**:
  - Image format conversion
  - File reading/writing
  - Format-specific operations (HEIC, etc.)

### 5. Main Application (`app/main.py`)
- **Purpose**: Application configuration and routing
- **Responsibilities**:
  - FastAPI app initialization
  - Route definitions
  - Middleware configuration
  - Dependency injection setup

## Data Flow

### Static Image Processing Flow

```
1. Client Request
   ↓
2. API Handler (handlers.py)
   - Validates file format
   - Reads file content
   ↓
3. Image Utils (image_utils.py)
   - Converts file to numpy array
   - Handles format-specific conversion (HEIC, etc.)
   ↓
4. Detection Service (detection_service.py)
   - Calls preprocessing service
   ↓
5. Preprocessing Service (preprocessing_service.py)
   - Enhances contrast
   - Applies thresholding
   - Extracts license plate region
   ↓
6. Detection Service (detection_service.py)
   - Runs EasyOCR on processed image
   - Filters and validates results
   - Draws polygon (if requested)
   ↓
7. Response Model (response_models.py)
   - Validates response data
   - Serializes to JSON
   ↓
8. API Handler (handlers.py)
   - Returns response to client
```

### Live Video Processing Flow

```
1. Client Request (Frame)
   ↓
2. API Handler (handlers.py)
   - Decodes frame from bytes
   ↓
3. Detection Service (detection_service.py)
   - Processes frame (same as static flow)
   ↓
4. Response Model (response_models.py)
   - Validates and serializes
   ↓
5. API Handler (handlers.py)
   - Returns response to client
```

## Design Patterns Used

### 1. Service Pattern
- Business logic is encapsulated in service classes
- Services are stateless and reusable
- Easy to test and mock

### 2. Dependency Injection
- Services are injected into handlers
- Allows for easy testing and swapping implementations

### 3. Factory Pattern (Implicit)
- Service initialization follows factory-like patterns
- EasyOCR reader is created once and reused

### 4. Strategy Pattern (Implicit)
- Different preprocessing strategies can be applied
- Detection strategies can be swapped

## Extensibility

### Adding New Preprocessing Techniques

```python
# In PreprocessingService
@staticmethod
def new_preprocessing_method(image: np.ndarray) -> np.ndarray:
    # Implementation
    return processed_image
```

### Adding New Detection Methods

```python
# In DetectionService
def detect_with_custom_method(self, image: np.ndarray):
    # Implementation
    pass
```

### Adding New Endpoints

```python
# In main.py
@app.post("/new-endpoint")
async def new_endpoint():
    # Implementation using existing handlers
    pass
```

## Testing Strategy

### Unit Testing
- Test each service independently
- Mock dependencies
- Test preprocessing functions
- Test detection logic

### Integration Testing
- Test API endpoints
- Test file upload handling
- Test error scenarios

### End-to-End Testing
- Test complete workflows
- Test with real images
- Test performance

## Performance Considerations

1. **EasyOCR Initialization**: Reader is initialized once and reused
2. **Image Processing**: Efficient numpy operations
3. **Memory Management**: Images are processed and released promptly
4. **Async Operations**: FastAPI async/await for concurrent requests

## Security Considerations

1. **File Validation**: File types and sizes are validated
2. **Error Handling**: Sensitive information is not exposed in errors
3. **Input Sanitization**: All inputs are validated
4. **Resource Limits**: File size limits prevent DoS attacks

## Future Enhancements

1. **Caching**: Cache detection results for repeated images
2. **Queue System**: Process requests asynchronously
3. **Database**: Store detection history
4. **Authentication**: Add API key authentication
5. **Rate Limiting**: Implement rate limiting
6. **GPU Support**: Enable GPU for faster processing
7. **Model Fine-tuning**: Fine-tune EasyOCR for Malaysian plates

