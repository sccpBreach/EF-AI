"""
OCR Handler
Optical Character Recognition untuk membaca text dari game
"""

import cv2
import numpy as np
from typing import Optional, List, Dict
import logging

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False
    pytesseract = None

logger = logging.getLogger(__name__)


class OCRHandler:
    """
    Handler untuk OCR menggunakan Tesseract
    """
    
    def __init__(self, lang: str = 'eng', whitelist: Optional[str] = None):
        """
        Args:
            lang: Language code untuk Tesseract
            whitelist: Character whitelist untuk hasil lebih akurat
        """
        self.lang = lang
        self.whitelist = whitelist
        
        if not TESSERACT_AVAILABLE:
            logger.warning("pytesseract not available. Install tesseract-ocr")
        
        logger.info(f"OCRHandler initialized with lang: {lang}")
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image untuk meningkatkan akurasi OCR
        """
        # Convert ke grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Thresholding
        _, thresh = cv2.threshold(gray, 0, 255, 
                                   cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Denoising
        denoised = cv2.fastNlMeansDenoising(thresh, None, 30)
        
        return denoised
    
    def read_text(self, image: np.ndarray, 
                  region: Optional[tuple] = None) -> str:
        """
        Baca text dari image atau region tertentu
        """
        if not TESSERACT_AVAILABLE:
            logger.error("Tesseract not available")
            return ""
        
        try:
            # Crop region jika specified
            if region:
                x, y, w, h = region
                cropped = image[y:y+h, x:x+w]
            else:
                cropped = image
            
            # Preprocess
            processed = self.preprocess_image(cropped)
            
            # Setup config
            config = f'--oem 3 --psm 6 -l {self.lang}'
            if self.whitelist:
                config += f' -c tessedit_char_whitelist={self.whitelist}'
            
            # Perform OCR
            text = pytesseract.image_to_string(processed, config=config)
            
            logger.debug(f"OCR result: {text.strip()}")
            return text.strip()
            
        except Exception as e:
            logger.error(f"OCR failed: {e}")
            return ""
    
    def read_numbers(self, image: np.ndarray, 
                     region: Optional[tuple] = None) -> int:
        """
        Baca angka dari image (untuk score, coins, gems, dll)
        """
        text = self.read_text(image, region)
        # Extract hanya angka
        numbers = ''.join(filter(str.isdigit, text))
        return int(numbers) if numbers else 0
    
    def find_text_regions(self, image: np.ndarray, 
                          keywords: List[str]) -> List[Dict]:
        """
        Find regions yang mengandung特定 keywords
        Returns list of dicts dengan text dan location
        """
        if not TESSERACT_AVAILABLE:
            return []
        
        try:
            # Preprocess
            processed = self.preprocess_image(image)
            
            # Get detailed OCR data
            data = pytesseract.image_to_data(processed, output_type=pytesseract.Output.DICT)
            
            results = []
            n_boxes = len(data['text'])
            
            for i in range(n_boxes):
                text = data['text'][i].strip()
                if text and any(keyword.lower() in text.lower() for keyword in keywords):
                    results.append({
                        'text': text,
                        'confidence': data['conf'][i],
                        'location': {
                            'x': data['left'][i],
                            'y': data['top'][i],
                            'width': data['width'][i],
                            'height': data['height'][i]
                        }
                    })
            
            logger.debug(f"Found {len(results)} text regions")
            return results
            
        except Exception as e:
            logger.error(f"Text region detection failed: {e}")
            return []
    
    def set_language(self, lang: str):
        """
        Change OCR language
        """
        self.lang = lang
        logger.info(f"OCR language changed to: {lang}")
