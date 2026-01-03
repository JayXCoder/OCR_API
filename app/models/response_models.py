"""Response models for API endpoints."""
from pydantic import BaseModel, Field
from typing import Optional


class LicensePlateResponse(BaseModel):
    """Response model for license plate detection."""
    
    number_plate: str = Field(..., description="Detected license plate number")
    confidence_rate: float = Field(..., ge=0.0, le=1.0, description="Confidence rate of detection (0.0 to 1.0)")
    annotated_image: Optional[str] = Field(
        None, 
        description="Base64-encoded JPEG image with polygon drawn around detected license plate and labels showing number plate and confidence rate. Format: 'data:image/jpeg;base64,{base64_string}'"
    )

