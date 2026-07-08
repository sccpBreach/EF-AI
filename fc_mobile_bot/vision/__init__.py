"""
Vision module initialization
Computer vision untuk deteksi elemen game FC Mobile
"""

from .screen_capture import ScreenCapture
from .template_matcher import TemplateMatcher
from .ocr_handler import OCRHandler

__version__ = "1.0.0"

__all__ = [
    "ScreenCapture",
    "TemplateMatcher",
    "OCRHandler",
]
