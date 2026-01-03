"""Utility functions for image processing."""
# Pillow compatibility fix - import first
from app.utils import pillow_compat  # noqa: F401

import cv2
import numpy as np
from PIL import Image
from typing import Union, List, Optional
import io
import tempfile
import os

# Try to import pyheif, but make it optional
# pyheif requires libheif system library to be installed
try:
    import pyheif  # type: ignore
    HEIC_SUPPORT = True
except ImportError:
    HEIC_SUPPORT = False
    pyheif = None  # type: ignore


class ImageUtils:
    """Utility class for image format conversion and processing."""
    
    @staticmethod
    def read_image(file_content: bytes, filename: str) -> np.ndarray:
        """
        Read image from bytes, supporting multiple formats including HEIC.
        
        Args:
            file_content: Image file content as bytes
            filename: Original filename to determine format
            
        Returns:
            Image as numpy array in BGR format (OpenCV format)
        """
        # Check if it's HEIC format
        if filename.lower().endswith(('.heic', '.heif')):
            if not HEIC_SUPPORT:
                raise ValueError(
                    f"HEIC format is not supported. pyheif is not installed. "
                    f"Please install libheif and pyheif to support HEIC images. "
                    f"On macOS: brew install libheif && pip install pyheif"
                )
            heif_file = pyheif.read(file_content)
            image = Image.frombytes(
                heif_file.mode,
                heif_file.size,
                heif_file.data,
                "raw",
                heif_file.mode,
                heif_file.stride,
            )
            # Convert PIL image to numpy array
            image_rgb = np.array(image)
            # Convert RGB to BGR for OpenCV
            image_bgr = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)
            return image_bgr
        
        # For other formats, use OpenCV
        nparr = np.frombuffer(file_content, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise ValueError(f"Could not decode image from file: {filename}")
        
        return image
    
    @staticmethod
    def bytes_to_image(image_bytes: bytes) -> np.ndarray:
        """
        Convert image bytes to numpy array.
        
        Args:
            image_bytes: Image as bytes
            
        Returns:
            Image as numpy array in BGR format
            
        Raises:
            ValueError: If image cannot be decoded
        """
        if not image_bytes or len(image_bytes) == 0:
            raise ValueError("Empty image bytes provided")
        
        try:
            nparr = np.frombuffer(image_bytes, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if image is None:
                raise ValueError("Could not decode image from bytes. Invalid or corrupted image data.")
            
            return image
        except Exception as e:
            raise ValueError(f"Error decoding image bytes: {str(e)}")
    
    @staticmethod
    def image_to_bytes(image: np.ndarray, format: str = 'jpg') -> bytes:
        """
        Convert numpy array image to bytes.
        
        Args:
            image: Image as numpy array
            format: Output format ('jpg' or 'png')
            
        Returns:
            Image as bytes
        """
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 90] if format == 'jpg' else [int(cv2.IMWRITE_PNG_COMPRESSION), 9]
        _, encoded_image = cv2.imencode(f'.{format}', image, encode_param)
        return encoded_image.tobytes()
    
    @staticmethod
    def is_video_file(filename: str) -> bool:
        """
        Check if file is a video file based on extension.
        
        Args:
            filename: File name to check
            
        Returns:
            True if file is a video, False otherwise
        """
        video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv', '.wmv'}
        file_ext = '.' + filename.split('.')[-1].lower()
        return file_ext in video_extensions
    
    @staticmethod
    def extract_frames_from_video(
        video_bytes: bytes, 
        filename: str,
        max_frames: Optional[int] = None,
        frame_interval: int = 10
    ) -> List[np.ndarray]:
        """
        Extract frames from video bytes.
        
        Args:
            video_bytes: Video file content as bytes
            filename: Original filename to determine format
            max_frames: Maximum number of frames to extract (None for all)
            frame_interval: Extract every Nth frame (default: 10, meaning every 10th frame)
            
        Returns:
            List of frames as numpy arrays in BGR format
            
        Raises:
            ValueError: If video cannot be decoded
        """
        if not video_bytes or len(video_bytes) == 0:
            raise ValueError("Empty video bytes provided")
        
        # Create temporary file to store video
        # OpenCV's VideoCapture needs a file path, not bytes directly
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as temp_file:
            try:
                temp_file.write(video_bytes)
                temp_file_path = temp_file.name
                
                # Open video file
                cap = cv2.VideoCapture(temp_file_path)
                
                if not cap.isOpened():
                    raise ValueError(f"Could not open video file: {filename}")
                
                frames = []
                frame_count = 0
                extracted_count = 0
                
                # Get video properties
                fps = cap.get(cv2.CAP_PROP_FPS)
                total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                
                # Extract frames
                while True:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    
                    # Extract frame based on interval
                    if frame_count % frame_interval == 0:
                        frames.append(frame)
                        extracted_count += 1
                        
                        # Stop if we've reached max_frames
                        if max_frames is not None and extracted_count >= max_frames:
                            break
                    
                    frame_count += 1
                
                cap.release()
                
                if not frames:
                    raise ValueError(f"No frames could be extracted from video: {filename}")
                
                return frames
                
            except Exception as e:
                raise ValueError(f"Error extracting frames from video: {str(e)}")
            finally:
                # Clean up temporary file
                if os.path.exists(temp_file_path):
                    try:
                        os.unlink(temp_file_path)
                    except Exception:
                        pass

