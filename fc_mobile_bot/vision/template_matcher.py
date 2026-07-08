"""
Template Matcher
Mencocokkan template images untuk deteksi UI elements dalam game
"""

import cv2
import numpy as np
from typing import Optional, Tuple, List, Dict
import logging
import os

logger = logging.getLogger(__name__)


class TemplateMatcher:
    """
    Matcher untuk mendeteksi UI elements menggunakan template matching
    """
    
    def __init__(self, threshold: float = 0.8):
        """
        Args:
            threshold: Threshold confidence untuk matching (0.0 - 1.0)
        """
        self.threshold = threshold
        self.templates: Dict[str, np.ndarray] = {}
        logger.info(f"TemplateMatcher initialized with threshold: {threshold}")
    
    def load_template(self, name: str, filepath: str) -> bool:
        """
        Load template image dari file
        """
        try:
            if not os.path.exists(filepath):
                logger.error(f"Template file not found: {filepath}")
                return False
            
            template = cv2.imread(filepath, cv2.IMREAD_COLOR)
            if template is None:
                logger.error(f"Failed to load template: {filepath}")
                return False
            
            self.templates[name] = template
            logger.info(f"Template loaded: {name} ({template.shape})")
            return True
            
        except Exception as e:
            logger.error(f"Error loading template: {e}")
            return False
    
    def add_template(self, name: str, image: np.ndarray):
        """
        Add template langsung dari numpy array
        """
        self.templates[name] = image
        logger.info(f"Template added: {name} ({image.shape})")
    
    def match(self, screen: np.ndarray, template_name: str) -> Optional[Dict]:
        """
        Match single template pada screen
        Returns dict dengan location dan confidence jika ditemukan
        """
        if template_name not in self.templates:
            logger.error(f"Template not found: {template_name}")
            return None
        
        template = self.templates[template_name]
        
        # Lakukan template matching
        result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
        
        if max_val >= self.threshold:
            h, w = template.shape[:2]
            return {
                "name": template_name,
                "confidence": float(max_val),
                "location": {
                    "top_left": (int(max_loc[0]), int(max_loc[1])),
                    "bottom_right": (int(max_loc[0] + w), int(max_loc[1] + h)),
                    "center": (int(max_loc[0] + w/2), int(max_loc[1] + h/2))
                },
                "size": (w, h)
            }
        
        return None
    
    def match_all(self, screen: np.ndarray, template_name: str, 
                  multi_threshold: float = 0.7) -> List[Dict]:
        """
        Match semua instance dari template pada screen
        """
        if template_name not in self.templates:
            logger.error(f"Template not found: {template_name}")
            return []
        
        template = self.templates[template_name]
        h, w = template.shape[:2]
        
        result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
        locations = np.where(result >= multi_threshold)
        
        matches = []
        seen_points = set()
        
        for pt in zip(*locations[::-1]):
            # Filter duplicate detections yang berdekatan
            if pt in seen_points:
                continue
            
            # Add point dan sekitarnya ke seen_points
            for dx in range(-5, 6):
                for dy in range(-5, 6):
                    seen_points.add((pt[0] + dx, pt[1] + dy))
            
            matches.append({
                "name": template_name,
                "confidence": float(result[pt[1], pt[0]]),
                "location": {
                    "top_left": (int(pt[0]), int(pt[1])),
                    "bottom_right": (int(pt[0] + w), int(pt[1] + h)),
                    "center": (int(pt[0] + w/2), int(pt[1] + h/2))
                },
                "size": (w, h)
            })
        
        # Sort by confidence
        matches.sort(key=lambda x: x["confidence"], reverse=True)
        
        logger.debug(f"Found {len(matches)} matches for {template_name}")
        return matches
    
    def match_multiple_templates(self, screen: np.ndarray, 
                                  template_names: List[str]) -> Dict[str, Optional[Dict]]:
        """
        Match multiple templates sekaligus
        Returns dict dengan hasil untuk setiap template
        """
        results = {}
        for name in template_names:
            results[name] = self.match(screen, name)
        return results
    
    def set_threshold(self, threshold: float):
        """
        Update matching threshold
        """
        self.threshold = max(0.0, min(1.0, threshold))
        logger.info(f"Threshold updated to: {self.threshold}")
    
    def clear_templates(self):
        """
        Clear semua loaded templates
        """
        self.templates.clear()
        logger.info("All templates cleared")
