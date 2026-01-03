"""Image preprocessing service for license plate detection."""
import cv2
import numpy as np
from typing import Tuple


class PreprocessingService:
    """Service responsible for preprocessing images to enhance license plate detection."""
    
    @staticmethod
    def preprocess_for_license_plate(image: np.ndarray) -> np.ndarray:
        """
        Preprocess image to enhance white text on black license plate.
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Preprocessed image
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply adaptive thresholding for better contrast
        # This works well for white text on black background
        thresh = cv2.adaptiveThreshold(
            blurred, 
            255, 
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY_INV, 
            11, 
            2
        )
        
        # Apply morphological operations to clean up the image
        kernel = np.ones((2, 2), np.uint8)
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        return cleaned
    
    @staticmethod
    def enhance_contrast(image: np.ndarray) -> np.ndarray:
        """
        Enhance contrast of the image.
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Contrast-enhanced image
        """
        if len(image.shape) == 3:
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            l = clahe.apply(l)
            enhanced = cv2.merge([l, a, b])
            enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
            return enhanced
        else:
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            return clahe.apply(image)
    
    @staticmethod
    def enhance_contrast_with_threshold(image: np.ndarray) -> np.ndarray:
        """
        Enhance contrast and apply thresholding for license plate detection.
        
        This combines contrast enhancement with adaptive thresholding to create
        a binary image that highlights text regions.
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Thresholded binary image (grayscale, 0-255)
        """
        # First enhance contrast
        enhanced = PreprocessingService.enhance_contrast(image)
        
        # Convert to grayscale if needed
        if len(enhanced.shape) == 3:
            gray = cv2.cvtColor(enhanced, cv2.COLOR_BGR2GRAY)
        else:
            gray = enhanced.copy()
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            blurred,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV,
            11,
            2
        )
        
        # Apply morphological operations to clean up
        kernel = np.ones((2, 2), np.uint8)
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        return cleaned
    
    @staticmethod
    def extract_license_plate_region(image: np.ndarray) -> Tuple[np.ndarray, Tuple[int, int, int, int]]:
        """
        Extract potential license plate region from image.
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Tuple of (extracted_region, bbox) where bbox is (x, y, w, h)
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image.copy()
        
        # Apply preprocessing
        processed = PreprocessingService.preprocess_for_license_plate(image)
        
        # Find contours
        contours, _ = cv2.findContours(processed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filter contours by aspect ratio and area (typical license plate dimensions)
        plate_contours = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            aspect_ratio = w / h if h > 0 else 0
            area = cv2.contourArea(contour)
            
            # Malaysian license plates typically have aspect ratio between 2:1 and 5:1
            if 2.0 <= aspect_ratio <= 5.0 and area > 1000:
                plate_contours.append((x, y, w, h, area))
        
        if not plate_contours:
            return image, (0, 0, image.shape[1], image.shape[0])
        
        # Get the largest contour (most likely to be the license plate)
        plate_contours.sort(key=lambda x: x[4], reverse=True)
        x, y, w, h, _ = plate_contours[0]
        
        # Extract region with some padding
        padding = 10
        x = max(0, x - padding)
        y = max(0, y - padding)
        w = min(image.shape[1] - x, w + 2 * padding)
        h = min(image.shape[0] - y, h + 2 * padding)
        
        region = image[y:y+h, x:x+w]
        return region, (x, y, w, h)

