"""FastAPI application main file."""
import logging
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.api.handlers import APIHandlers
from app.models.response_models import LicensePlateResponse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

app = FastAPI(
    title="Malaysia License Plate OCR API",
    description="API for detecting and recognizing Malaysian license plates using EasyOCR and OpenCV",
    version="1.0.0"
)

# Add CORS middleware to handle frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize handlers
handlers = APIHandlers()


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Malaysia License Plate OCR API",
        "endpoints": {
            "/live": "POST - Process live video stream",
            "/static": "POST - Process static image or MP4 video",
            "/docs": "GET - API documentation"
        }
    }


@app.post("/static", response_model=LicensePlateResponse)
async def process_static_image(file: UploadFile = File(...)):
    """
    Process a static image or video file for license plate detection.
    
    Supports formats: JPG, PNG, HEIC, MP4
    
    For video files (MP4), the endpoint extracts frames and processes them
    to find the best license plate detection result.
    
    Returns:
        LicensePlateResponse with detected plate number and confidence rate
    """
    return await handlers.process_static_image(file)


@app.post("/live", response_model=LicensePlateResponse)
async def process_live_video(frame: UploadFile = File(...)):
    """
    Process a frame from live video stream for license plate detection.
    
    Accepts JPEG-encoded video frames.
    
    Returns:
        LicensePlateResponse with detected plate number and confidence rate
    """
    try:
        frame_bytes = await frame.read()
        if not frame_bytes:
            return LicensePlateResponse(number_plate="", confidence_rate=0.0)
        return await handlers.process_live_frame(frame_bytes)
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logging.error(f"Error in /live endpoint: {str(e)}", exc_info=True)
        # Return empty response instead of 500 error to prevent frontend crashes
        return LicensePlateResponse(number_plate="", confidence_rate=0.0)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

