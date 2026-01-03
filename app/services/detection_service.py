"""License plate detection service using EasyOCR."""
# Pillow compatibility fix for EasyOCR - must be before easyocr import
# Import the compatibility module first to patch PIL.Image.ANTIALIAS
from app.utils import pillow_compat  # noqa: F401

# Now import easyocr (it will use the patched PIL.Image)
import easyocr
import cv2
import numpy as np
import logging
import os
from datetime import datetime
from typing import List, Tuple, Optional
from app.services.preprocessing_service import PreprocessingService

# Set up logging
logger = logging.getLogger(__name__)


class DetectionService:
    """Service responsible for detecting license plates using EasyOCR."""
    
    def __init__(self):
        """Initialize EasyOCR reader for English characters and numbers."""
        # Initialize EasyOCR with English language
        # Using GPU if available, otherwise CPU
        self.reader = easyocr.Reader(['en'], gpu=False)
        # Ensure result directory exists
        self.result_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'result')
        os.makedirs(self.result_dir, exist_ok=True)
    
    def _save_preprocessed_image(self, processed_image: np.ndarray, identifier: Optional[str] = None) -> None:
        """
        Save preprocessed image to result folder.
        
        Args:
            processed_image: Preprocessed image as numpy array
            identifier: Optional identifier (filename or frame number) for naming the saved image
        """
        try:
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]  # Include milliseconds
            
            if identifier:
                # Clean identifier for filename (remove path separators and special chars)
                safe_identifier = "".join(c for c in identifier if c.isalnum() or c in ('-', '_', '.'))[:50]
                filename = f"preprocessed_{safe_identifier}_{timestamp}.jpg"
            else:
                filename = f"preprocessed_{timestamp}.jpg"
            
            filepath = os.path.join(self.result_dir, filename)
            cv2.imwrite(filepath, processed_image)
            logger.info(f"Saved preprocessed image to: {filepath}")
        except Exception as e:
            logger.error(f"Error saving preprocessed image: {str(e)}")
    
    def _get_bbox_center(self, bbox_coords: List) -> Tuple[float, float]:
        """
        Get center point of bounding box.
        
        Args:
            bbox_coords: List of 4 points defining bounding box
            
        Returns:
            Tuple of (center_x, center_y)
        """
        if not bbox_coords or len(bbox_coords) < 4:
            return (0.0, 0.0)
        
        x_coords = [pt[0] for pt in bbox_coords[:4]]
        y_coords = [pt[1] for pt in bbox_coords[:4]]
        center_x = sum(x_coords) / len(x_coords)
        center_y = sum(y_coords) / len(y_coords)
        return (center_x, center_y)
    
    def _get_bbox_size(self, bbox_coords: List) -> Tuple[float, float]:
        """
        Get width and height of bounding box.
        
        Args:
            bbox_coords: List of 4 points defining bounding box
            
        Returns:
            Tuple of (width, height)
        """
        if not bbox_coords or len(bbox_coords) < 4:
            return (0.0, 0.0)
        
        x_coords = [pt[0] for pt in bbox_coords[:4]]
        y_coords = [pt[1] for pt in bbox_coords[:4]]
        width = max(x_coords) - min(x_coords)
        height = max(y_coords) - min(y_coords)
        return (width, height)
    
    def _are_results_nearby(
        self, 
        bbox1: List, 
        bbox2: List, 
        max_horizontal_distance: float = 100.0,
        max_vertical_distance: float = 50.0
    ) -> bool:
        """
        Check if two bounding boxes are nearby (likely part of same license plate).
        
        For two-line plates, text should be:
        - Vertically close (one above the other)
        - Horizontally aligned (similar X positions)
        
        Args:
            bbox1: First bounding box coordinates
            bbox2: Second bounding box coordinates
            max_horizontal_distance: Maximum horizontal distance between boxes
            max_vertical_distance: Maximum vertical distance between boxes
            
        Returns:
            True if boxes are nearby, False otherwise
        """
        try:
            center1 = self._get_bbox_center(bbox1)
            center2 = self._get_bbox_center(bbox2)
            size1 = self._get_bbox_size(bbox1)
            size2 = self._get_bbox_size(bbox2)
            
            # Calculate distances
            horizontal_dist = abs(center1[0] - center2[0])
            vertical_dist = abs(center1[1] - center2[1])
            
            # Use average box size to normalize distances
            avg_width = (size1[0] + size2[0]) / 2
            avg_height = (size1[1] + size2[1]) / 2
            
            # For two-line plates: check if vertically stacked (one above the other)
            # They should be close horizontally (aligned) and reasonably close vertically
            is_horizontally_aligned = horizontal_dist <= max(avg_width * 1.5, max_horizontal_distance)
            is_vertically_close = vertical_dist <= max(avg_height * 3.0, max_vertical_distance)
            
            # For single-line plates: check if horizontally close
            is_horizontally_close = horizontal_dist <= max(avg_width * 2.5, max_horizontal_distance)
            is_vertically_aligned = vertical_dist <= max(avg_height * 1.5, max_vertical_distance)
            
            # They should be nearby in at least one configuration (two-line or single-line)
            return (is_horizontally_aligned and is_vertically_close) or (is_horizontally_close and is_vertically_aligned)
        except Exception as e:
            logger.warning(f"Error checking if results are nearby: {str(e)}")
            return False
    
    def _group_nearby_results(
        self, 
        valid_results: List[Tuple]
    ) -> List[List[Tuple]]:
        """
        Group OCR results that are nearby (likely part of same license plate).
        
        Args:
            valid_results: List of (bbox_coords, cleaned_text, confidence, used_region) tuples
            
        Returns:
            List of groups, where each group is a list of results that belong together
        """
        if not valid_results:
            return []
        
        groups = []
        used = set()
        
        for i, result1 in enumerate(valid_results):
            if i in used:
                continue
            
            bbox1, text1, conf1, used_region1 = result1
            current_group = [result1]
            used.add(i)
            
            # Find all nearby results
            for j, result2 in enumerate(valid_results):
                if j in used or i == j:
                    continue
                
                bbox2, text2, conf2, used_region2 = result2
                if self._are_results_nearby(bbox1, bbox2):
                    current_group.append(result2)
                    used.add(j)
            
            groups.append(current_group)
        
        return groups
    
    def _combine_grouped_text(
        self, 
        group: List[Tuple]
    ) -> Tuple[str, float, List]:
        """
        Combine text from a group of OCR results.
        
        For two-line plates, combines text from top to bottom or left to right.
        
        Args:
            group: List of (bbox_coords, cleaned_text, confidence, used_region) tuples
            
        Returns:
            Tuple of (combined_text, average_confidence, combined_bbox_coords)
        """
        if not group:
            return ("", 0.0, [])
        
        if len(group) == 1:
            bbox, text, conf, _ = group[0]
            return (text, conf, bbox)
        
        # Sort by vertical position (top to bottom) for two-line plates
        # If similar Y positions, sort by horizontal position (left to right)
        sorted_group = sorted(group, key=lambda x: (
            self._get_bbox_center(x[0])[1],  # Sort by Y (top to bottom)
            self._get_bbox_center(x[0])[0]  # Then by X (left to right)
        ))
        
        # Combine text
        combined_text = ""
        total_confidence = 0.0
        all_bbox_points = []
        
        for bbox, text, conf, _ in sorted_group:
            combined_text += text
            total_confidence += conf
            if isinstance(bbox, list):
                all_bbox_points.extend(bbox[:4])
        
        avg_confidence = total_confidence / len(sorted_group) if sorted_group else 0.0
        
        # Create combined bounding box from all points
        # Use list format to match EasyOCR's bbox format
        if all_bbox_points:
            x_coords = [pt[0] for pt in all_bbox_points]
            y_coords = [pt[1] for pt in all_bbox_points]
            combined_bbox = [
                [int(min(x_coords)), int(min(y_coords))],  # Top-left
                [int(max(x_coords)), int(min(y_coords))],  # Top-right
                [int(max(x_coords)), int(max(y_coords))],  # Bottom-right
                [int(min(x_coords)), int(max(y_coords))]   # Bottom-left
            ]
        else:
            combined_bbox = sorted_group[0][0] if sorted_group else []
        
        return (combined_text, avg_confidence, combined_bbox)
    
    def detect_license_plate(
        self, 
        image: np.ndarray, 
        draw_polygon: bool = False,
        save_preprocessed: bool = True,
        identifier: Optional[str] = None
    ) -> Tuple[Optional[str], float, Optional[np.ndarray], Optional[List[Tuple[int, int]]]]:
        """
        Detect license plate in image.
        
        Args:
            image: Input image as numpy array
            draw_polygon: Whether to draw polygon on the image
            save_preprocessed: Whether to save preprocessed image to result folder
            identifier: Optional identifier (filename) for naming the saved preprocessed image
            
        Returns:
            Tuple of (detected_text, confidence, annotated_image, polygon_points)
        """
        try:
            # Validate input image
            if image is None or image.size == 0:
                logger.warning("Invalid or empty image provided")
                annotated_image = image.copy() if draw_polygon and image is not None else None
                return None, 0.0, annotated_image, None
            
            # Preprocess image
            try:
                processed_image = PreprocessingService.enhance_contrast(image)
                # Save preprocessed image with thresholding if requested
                if save_preprocessed:
                    try:
                        # Save the thresholded version (what's actually used for detection)
                        thresholded_image = PreprocessingService.enhance_contrast_with_threshold(image)
                        self._save_preprocessed_image(thresholded_image, identifier)
                    except Exception as e:
                        logger.warning(f"Error saving thresholded image, saving contrast-enhanced instead: {str(e)}")
                        # Fallback to saving contrast-enhanced version
                        self._save_preprocessed_image(processed_image, identifier)
            except Exception as e:
                logger.error(f"Error in image preprocessing: {str(e)}")
                processed_image = image  # Fallback to original image
            
            # Try to extract license plate region first
            try:
                plate_region, bbox = PreprocessingService.extract_license_plate_region(processed_image)
            except Exception as e:
                logger.warning(f"Error extracting plate region: {str(e)}, using full image")
                plate_region = processed_image
                bbox = (0, 0, processed_image.shape[1], processed_image.shape[0])
            
            # Use EasyOCR to read text from the plate region
            try:
                results = self.reader.readtext(plate_region)
                used_region = True
            except Exception as e:
                logger.error(f"Error reading text from plate region: {str(e)}")
                results = []
                used_region = True
            
            if not results:
                # If no results in region, try full image
                try:
                    results = self.reader.readtext(processed_image)
                    used_region = False
                except Exception as e:
                    logger.error(f"Error reading text from full image: {str(e)}")
                    results = []
            
            if not results:
                annotated_image = image.copy() if draw_polygon else None
                return None, 0.0, annotated_image, None
        
            # Filter and process results
            # Malaysian license plates typically contain alphanumeric characters
            valid_results = []
            for result in results:
                try:
                    if len(result) >= 3:
                        bbox_coords, text, confidence = result[0], result[1], result[2]
                        # Clean text (remove spaces, keep alphanumeric)
                        cleaned_text = ''.join(c for c in text.upper() if c.isalnum())
                        # Accept shorter text (minimum 2 chars) as it might be part of a two-line plate
                        if len(cleaned_text) >= 2:
                            valid_results.append((bbox_coords, cleaned_text, confidence, used_region))
                except Exception as e:
                    logger.warning(f"Error processing OCR result: {str(e)}")
                    continue
            
            if not valid_results:
                annotated_image = image.copy() if draw_polygon else None
                return None, 0.0, annotated_image, None
            
            # Group nearby results (for two-line license plates)
            groups = self._group_nearby_results(valid_results)
            
            # Combine text from each group and find the best result
            combined_results = []
            for group in groups:
                combined_text, avg_confidence, combined_bbox = self._combine_grouped_text(group)
                # Only consider if combined text meets minimum length for license plate
                if len(combined_text) >= 3:
                    combined_results.append((combined_bbox, combined_text, avg_confidence, used_region))
            
            # If no combined results meet criteria, try individual results
            if not combined_results:
                # Fallback to individual results
                for bbox, text, conf, used_reg in valid_results:
                    if len(text) >= 3:
                        combined_results.append((bbox, text, conf, used_reg))
            
            if not combined_results:
                annotated_image = image.copy() if draw_polygon else None
                return None, 0.0, annotated_image, None
            
            # Get the result with highest confidence
            best_result = max(combined_results, key=lambda x: x[2])
            bbox_coords, detected_text, confidence, used_region = best_result
            
            annotated_image = None
            polygon_points = None
            
            if draw_polygon:
                try:
                    annotated_image = image.copy()
                    
                    # Convert bbox coordinates to polygon points
                    # EasyOCR returns bbox as list of 4 points
                    if isinstance(bbox_coords, list) and len(bbox_coords) >= 4:
                        # Adjust coordinates to original image if we used plate region
                        if used_region and plate_region.shape != image.shape:
                            x_offset, y_offset = bbox[0], bbox[1]
                            polygon_points = [
                                (int(pt[0] + x_offset), int(pt[1] + y_offset))
                                for pt in bbox_coords[:4]
                            ]
                        else:
                            polygon_points = [(int(pt[0]), int(pt[1])) for pt in bbox_coords[:4]]
                        
                        # Draw polygon
                        pts = np.array(polygon_points, np.int32)
                        cv2.polylines(annotated_image, [pts], True, (0, 255, 0), 2)
                        
                        # Calculate label positions
                        label_x = polygon_points[0][0]
                        label_y = polygon_points[0][1] - 10 if polygon_points[0][1] > 20 else polygon_points[0][1] + 30
                        
                        # Draw number plate label (above confidence)
                        if detected_text:
                            plate_label_y = label_y - 25 if label_y > 25 else label_y + 50
                            cv2.putText(
                                annotated_image,
                                f"Plate: {detected_text}",
                                (label_x, plate_label_y),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.7,
                                (0, 255, 0),
                                2
                            )
                        
                        # Draw confidence label
                        confidence_text = f"Confidence: {confidence:.2%}"
                        cv2.putText(
                            annotated_image,
                            confidence_text,
                            (label_x, label_y),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.6,
                            (0, 255, 0),
                            2
                        )
                except Exception as e:
                    logger.error(f"Error drawing polygon: {str(e)}")
                    annotated_image = image.copy()
            
            return detected_text, confidence, annotated_image, polygon_points
            
        except Exception as e:
            logger.error(f"Unexpected error in detect_license_plate: {str(e)}", exc_info=True)
            # Return safe defaults instead of crashing
            annotated_image = image.copy() if draw_polygon and image is not None else None
            return None, 0.0, annotated_image, None
    
    def detect_from_frame(
        self, 
        frame: np.ndarray,
        save_preprocessed: bool = True,
        identifier: Optional[str] = None
    ) -> Tuple[Optional[str], float, np.ndarray]:
        """
        Detect license plate from a video frame.
        
        Args:
            frame: Video frame as numpy array
            save_preprocessed: Whether to save preprocessed image to result folder
            identifier: Optional identifier (frame number or filename) for naming the saved preprocessed image
            
        Returns:
            Tuple of (detected_text, confidence, annotated_frame)
        """
        try:
            # Validate frame
            if frame is None or frame.size == 0:
                logger.warning("Invalid or empty frame provided")
                return None, 0.0, frame.copy() if frame is not None else np.array([])
            
            text, confidence, annotated_frame, _ = self.detect_license_plate(
                frame, 
                draw_polygon=True,
                save_preprocessed=save_preprocessed,
                identifier=identifier
            )
            
            if annotated_frame is None:
                annotated_frame = frame.copy()
            
            return text, confidence, annotated_frame
        except Exception as e:
            logger.error(f"Error in detect_from_frame: {str(e)}", exc_info=True)
            # Return safe defaults
            annotated_frame = frame.copy() if frame is not None else np.array([])
            return None, 0.0, annotated_frame

