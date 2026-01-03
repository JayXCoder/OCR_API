"""API handlers for license plate detection endpoints."""
import cv2
import numpy as np
import base64
import logging
from datetime import datetime
from fastapi import UploadFile, HTTPException
from typing import Optional
from app.services.detection_service import DetectionService
from app.utils.image_utils import ImageUtils, HEIC_SUPPORT
from app.models.response_models import LicensePlateResponse

# Set up logging
logger = logging.getLogger(__name__)


class APIHandlers:
    """Handler class for API endpoints."""
    
    def __init__(self):
        """Initialize detection service."""
        self.detection_service = DetectionService()
    
    async def process_static_image(
        self, 
        file: UploadFile
    ) -> LicensePlateResponse:
        """
        Process static image or video file for license plate detection.
        
        Args:
            file: Uploaded image or video file
            
        Returns:
            LicensePlateResponse with detected plate and confidence
        """
        # Validate file type
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        # Build allowed extensions list based on HEIC support
        allowed_extensions = {'.jpg', '.jpeg', '.png', '.mp4'}
        if HEIC_SUPPORT:
            allowed_extensions.update({'.heic', '.heif'})
        
        file_ext = '.' + file.filename.split('.')[-1].lower()
        
        if file_ext not in allowed_extensions:
            error_msg = f"Unsupported file format. Allowed: {', '.join(sorted(allowed_extensions))}"
            if file_ext in {'.heic', '.heif'} and not HEIC_SUPPORT:
                error_msg += ". HEIC support is not available. Please install libheif and pyheif."
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Read file content
        try:
            file_content = await file.read()
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")
        
        # Check if it's a video file
        if ImageUtils.is_video_file(file.filename):
            # Process video file
            return await self._process_video(file_content, file.filename)
        else:
            # Process image file
            try:
                image = ImageUtils.read_image(file_content, file.filename)
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Error reading image: {str(e)}")
            
            # Detect license plate
            detected_text, confidence, annotated_image, _ = self.detection_service.detect_license_plate(
                image, 
                draw_polygon=True,
                save_preprocessed=True,
                identifier=file.filename
            )
            
            if detected_text is None:
                detected_text = ""
                confidence = 0.0
            
            # Encode annotated image to base64
            annotated_image_base64 = None
            if annotated_image is not None:
                try:
                    # Encode image to JPEG bytes
                    _, buffer = cv2.imencode('.jpg', annotated_image, [cv2.IMWRITE_JPEG_QUALITY, 90])
                    # Convert to base64
                    image_base64 = base64.b64encode(buffer).decode('utf-8')
                    # Format as data URI
                    annotated_image_base64 = f"data:image/jpeg;base64,{image_base64}"
                except Exception as e:
                    logger.error(f"Error encoding annotated image: {str(e)}")
                    annotated_image_base64 = None
            
            return LicensePlateResponse(
                number_plate=detected_text,
                confidence_rate=confidence,
                annotated_image=annotated_image_base64
            )
    
    async def _process_video(
        self,
        video_bytes: bytes,
        filename: str
    ) -> LicensePlateResponse:
        """
        Process video file for license plate detection.
        
        Extracts frames from video and processes them to find the best result.
        
        Args:
            video_bytes: Video file content as bytes
            filename: Original filename
            
        Returns:
            LicensePlateResponse with detected plate and confidence (best result from all frames)
        """
        try:
            # Extract frames from video (sample every 10th frame, max 30 frames)
            frames = ImageUtils.extract_frames_from_video(
                video_bytes, 
                filename,
                max_frames=30,
                frame_interval=10
            )
            
            if not frames:
                return LicensePlateResponse(
                    number_plate="",
                    confidence_rate=0.0,
                    annotated_image=None
                )
            
            # Process each frame and collect results
            best_result = None
            best_confidence = 0.0
            best_annotated_frame = None
            
            for idx, frame in enumerate(frames):
                try:
                    # Create identifier with filename and frame number
                    frame_identifier = f"{filename}_frame_{idx}"
                    detected_text, confidence, annotated_frame, _ = self.detection_service.detect_license_plate(
                        frame,
                        draw_polygon=True,
                        save_preprocessed=True,
                        identifier=frame_identifier
                    )
                    
                    # Update best result if this one has higher confidence
                    if detected_text and confidence > best_confidence:
                        best_result = detected_text
                        best_confidence = confidence
                        best_annotated_frame = annotated_frame
                except Exception as e:
                    logger.warning(f"Error processing frame: {str(e)}")
                    continue
            
            # If no results found, return empty response
            if best_result is None:
                return LicensePlateResponse(
                    number_plate="",
                    confidence_rate=0.0,
                    annotated_image=None
                )
            
            # Encode best annotated frame to base64
            annotated_image_base64 = None
            if best_annotated_frame is not None:
                try:
                    # Encode image to JPEG bytes
                    _, buffer = cv2.imencode('.jpg', best_annotated_frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
                    # Convert to base64
                    image_base64 = base64.b64encode(buffer).decode('utf-8')
                    # Format as data URI
                    annotated_image_base64 = f"data:image/jpeg;base64,{image_base64}"
                except Exception as e:
                    logger.error(f"Error encoding annotated image: {str(e)}")
                    annotated_image_base64 = None
            
            return LicensePlateResponse(
                number_plate=best_result,
                confidence_rate=best_confidence,
                annotated_image=annotated_image_base64
            )
            
        except Exception as e:
            logger.error(f"Error processing video: {str(e)}", exc_info=True)
            raise HTTPException(status_code=400, detail=f"Error processing video: {str(e)}")
    
    async def process_live_frame(
        self, 
        frame_bytes: bytes
    ) -> LicensePlateResponse:
        """
        Process a single frame from live video stream.
        
        Args:
            frame_bytes: Frame as bytes (JPEG encoded)
            
        Returns:
            LicensePlateResponse with detected plate and confidence
        """
        try:
            # Validate frame bytes
            if not frame_bytes or len(frame_bytes) == 0:
                logger.warning("Received empty frame bytes")
                return LicensePlateResponse(
                    number_plate="",
                    confidence_rate=0.0,
                    annotated_image=None
                )
            
            # Decode frame from bytes
            try:
                image = ImageUtils.bytes_to_image(frame_bytes)
            except Exception as e:
                logger.error(f"Error decoding frame: {str(e)}")
                raise HTTPException(status_code=400, detail=f"Error decoding frame: {str(e)}")
            
            # Validate image
            if image is None or image.size == 0:
                logger.warning("Decoded image is empty or invalid")
                return LicensePlateResponse(
                    number_plate="",
                    confidence_rate=0.0,
                    annotated_image=None
                )
            
            # Detect license plate with error handling
            try:
                # Create identifier with timestamp for live frames
                frame_identifier = f"live_frame_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')[:-3]}"
                detected_text, confidence, annotated_frame = self.detection_service.detect_from_frame(
                    image,
                    save_preprocessed=True,
                    identifier=frame_identifier
                )
            except Exception as e:
                logger.error(f"Error during license plate detection: {str(e)}", exc_info=True)
                # Return empty result instead of crashing
                return LicensePlateResponse(
                    number_plate="",
                    confidence_rate=0.0,
                    annotated_image=None
                )
            
            if detected_text is None:
                detected_text = ""
                confidence = 0.0
            
            # Encode annotated image to base64
            annotated_image_base64 = None
            if annotated_frame is not None:
                try:
                    # Encode image to JPEG bytes
                    _, buffer = cv2.imencode('.jpg', annotated_frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
                    # Convert to base64
                    image_base64 = base64.b64encode(buffer).decode('utf-8')
                    # Format as data URI
                    annotated_image_base64 = f"data:image/jpeg;base64,{image_base64}"
                except Exception as e:
                    logger.error(f"Error encoding annotated image: {str(e)}")
                    annotated_image_base64 = None
            
            return LicensePlateResponse(
                number_plate=detected_text,
                confidence_rate=confidence,
                annotated_image=annotated_image_base64
            )
            
        except HTTPException:
            # Re-raise HTTP exceptions
            raise
        except Exception as e:
            # Catch any other unexpected errors
            logger.error(f"Unexpected error processing live frame: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=500, 
                detail=f"Internal server error processing frame: {str(e)}"
            )

