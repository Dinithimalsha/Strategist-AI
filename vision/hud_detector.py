import cv2
import numpy as np
import logging

class HUDDetector:
    """
    Detects HUD elements using Computer Vision.
    Currently supports:
    - Yellow Flag detection (using HSV color thresholding)
    """
    
    def __init__(self):
        # Define Yellow Flag color range in HSV
        # F1 games usually use a bright yellow
        self.yellow_lower = np.array([20, 100, 100])
        self.yellow_upper = np.array([40, 255, 255])
        
        # Region of Interest (ROI) for flags - usually top of screen
        # Normalized coordinates (y_start, y_end, x_start, x_end)
        # Assuming flags appear in the top 20% of the screen
        self.flag_roi = (0.0, 0.2, 0.0, 1.0) 
        
    def detect_yellow_flag(self, frame):
        """
        Check for yellow flag in the frame.
        Returns: True if detected, False otherwise.
        """
        if frame is None:
            return False
            
        try:
            height, width = frame.shape[:2]
            
            # Extract ROI
            y1 = int(height * self.flag_roi[0])
            y2 = int(height * self.flag_roi[1])
            x1 = int(width * self.flag_roi[2])
            x2 = int(width * self.flag_roi[3])
            
            roi = frame[y1:y2, x1:x2]
            
            # Convert to HSV
            hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
            
            # Threshold the HSV image to get only yellow colors
            mask = cv2.inRange(hsv, self.yellow_lower, self.yellow_upper)
            
            # Calculate percentage of yellow pixels
            yellow_pixels = cv2.countNonZero(mask)
            total_pixels = mask.size
            yellow_ratio = yellow_pixels / total_pixels
            
            # If significant yellow is present (e.g., > 0.5% of the top area), assume flag
            # This threshold might need tuning based on the specific game HUD size
            if yellow_ratio > 0.005: 
                return True
                
            return False
            
        except Exception as e:
            logging.error(f"Error in yellow flag detection: {e}")
            return False

    def detect_lockup(self, frame):
        """
        Detect tire lockup smoke.
        (Placeholder for future implementation using smoke color/texture analysis)
        """
        # Future: Look for white/grey smoke puffs near wheel regions
        return False
