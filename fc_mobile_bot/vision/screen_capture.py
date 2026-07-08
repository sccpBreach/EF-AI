"""
Screen Capture Handler
Menangani screenshot dan image processing untuk computer vision
"""

import cv2
import numpy as np
from PIL import Image
import pyautogui
from typing import Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class ScreenCapture:
    """
    Handler untuk mengambil dan memproses screenshot dari game
    """
    
    def __init__(self, region: Optional[Tuple[int, int, int, int]] = None):
        """
        Args:
            region: (x, y, width, height) untuk capture area spesifik
                    Jika None, akan capture full screen
        """
        self.region = region
        logger.info(f"ScreenCapture initialized with region: {region}")
    
    def capture(self) -> Optional[np.ndarray]:
        """
        Ambil screenshot dan return sebagai numpy array (OpenCV format)
        """
        try:
            # Ambil screenshot menggunakan pyautogui
            if self.region:
                screenshot = pyautogui.screenshot(region=self.region)
            else:
                screenshot = pyautogui.screenshot()
            
            # Convert PIL Image ke numpy array
            image = np.array(screenshot)
            
            # Convert RGB ke BGR (OpenCV format)
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            
            logger.debug(f"Screenshot captured: {image.shape}")
            return image
            
        except Exception as e:
            logger.error(f"Failed to capture screenshot: {e}")
            return None
    
    def capture_and_save(self, filepath: str) -> bool:
        """
        Ambil screenshot dan simpan ke file
        """
        try:
            image = self.capture()
            if image is not None:
                cv2.imwrite(filepath, image)
                logger.info(f"Screenshot saved to: {filepath}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to save screenshot: {e}")
            return False
    
    def get_screen_resolution(self) -> Tuple[int, int]:
        """
        Dapatkan resolusi layar
        """
        width, height = pyautogui.size()
        return (width, height)
    
    def set_region(self, x: int, y: int, width: int, height: int):
        """
        Set region untuk screenshot
        """
        self.region = (x, y, width, height)
        logger.info(f"Capture region set to: {self.region}")
    
    def clear_region(self):
        """
        Clear region, akan capture full screen
        """
        self.region = None
        logger.info("Capture region cleared")
