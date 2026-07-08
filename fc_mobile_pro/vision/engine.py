"""
Advanced Computer Vision Engine for FC Mobile
Supports template matching, object detection (YOLO), and OCR
"""
import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from pathlib import Path
import time
from abc import ABC, abstractmethod

try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False

try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False

from ..utils import get_logger, get_monitor

logger = get_logger("vision")


class BaseVisionEngine(ABC):
    """Abstract base class for vision engines"""
    
    @abstractmethod
    def detect(self, frame: np.ndarray) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def initialize(self) -> bool:
        pass


class TemplateMatcher(BaseVisionEngine):
    """Template matching for UI element detection"""
    
    def __init__(self, templates_dir: str = "data/templates", threshold: float = 0.75):
        self.templates_dir = Path(templates_dir)
        self.threshold = threshold
        self.templates: Dict[str, np.ndarray] = {}
        self._load_templates()
        
    def _load_templates(self):
        """Load all template images from directory"""
        if not self.templates_dir.exists():
            self.templates_dir.mkdir(parents=True, exist_ok=True)
            logger.warning(f"Templates directory created at {self.templates_dir}")
            return
        
        for template_file in self.templates_dir.glob("*.png"):
            name = template_file.stem
            template = cv2.imread(str(template_file), cv2.IMREAD_GRAYSCALE)
            if template is not None:
                self.templates[name] = template
                logger.debug(f"Loaded template: {name} ({template.shape})")
    
    def add_template(self, name: str, image_path: str):
        """Add a new template"""
        template = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if template is not None:
            self.templates[name] = template
            # Save to templates directory
            save_path = self.templates_dir / f"{name}.png"
            cv2.imwrite(str(save_path), template)
            logger.info(f"Added template: {name}")
    
    def detect(self, frame: np.ndarray) -> Dict[str, Any]:
        """Detect all templates in frame"""
        results = {}
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if len(frame.shape) == 3 else frame
        
        for name, template in self.templates.items():
            match = self._match_template(gray, template)
            if match:
                results[name] = match
        
        return results
    
    def _match_template(self, frame: np.ndarray, template: np.ndarray) -> Optional[Dict]:
        """Match single template against frame"""
        if template.shape[0] > frame.shape[0] or template.shape[1] > frame.shape[1]:
            return None
        
        result = cv2.matchTemplate(frame, template, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
        
        if max_val >= self.threshold:
            h, w = template.shape
            return {
                "confidence": float(max_val),
                "location": {
                    "x": int(max_loc[0]),
                    "y": int(max_loc[1]),
                    "width": int(w),
                    "height": int(h)
                },
                "center": {
                    "x": int(max_loc[0] + w / 2),
                    "y": int(max_loc[1] + h / 2)
                }
            }
        return None
    
    def find_best_match(self, frame: np.ndarray) -> Optional[Tuple[str, Dict]]:
        """Find the best matching template"""
        matches = self.detect(frame)
        if not matches:
            return None
        
        best_name = max(matches.keys(), key=lambda k: matches[k]["confidence"])
        return (best_name, matches[best_name])
    
    def initialize(self) -> bool:
        """Initialize template matcher"""
        self._load_templates()
        return len(self.templates) > 0


class YOLODetector(BaseVisionEngine):
    """YOLO-based object detector for game elements"""
    
    def __init__(self, model_path: Optional[str] = None, confidence: float = 0.5):
        self.model_path = model_path
        self.confidence = confidence
        self.model = None
        self.class_names = []
        
    def initialize(self) -> bool:
        """Initialize YOLO model"""
        if not YOLO_AVAILABLE:
            logger.error("Ultralytics YOLO not available")
            return False
        
        try:
            if self.model_path:
                self.model = YOLO(self.model_path)
            else:
                # Use pre-trained YOLOv8 nano for general detection
                self.model = YOLO('yolov8n.pt')
            
            self.class_names = self.model.names
            logger.info(f"YOLO model initialized with {len(self.class_names)} classes")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize YOLO: {e}")
            return False
    
    def detect(self, frame: np.ndarray) -> Dict[str, Any]:
        """Detect objects in frame using YOLO"""
        if not self.model:
            return {"objects": []}
        
        monitor = get_monitor()
        with monitor.measure_reaction("yolo_detection"):
            results = self.model(frame, conf=self.confidence, verbose=False)
            
            objects = []
            for result in results:
                boxes = result.boxes
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    cls_id = int(box.cls[0])
                    conf = float(box.conf[0])
                    
                    objects.append({
                        "class": self.class_names[cls_id],
                        "class_id": cls_id,
                        "confidence": conf,
                        "bbox": {
                            "x1": int(x1),
                            "y1": int(y1),
                            "x2": int(x2),
                            "y2": int(y2)
                        },
                        "center": {
                            "x": int((x1 + x2) / 2),
                            "y": int((y1 + y2) / 2)
                        }
                    })
            
            return {"objects": objects}


class OCREngine(BaseVisionEngine):
    """OCR engine for text recognition in game"""
    
    def __init__(self, languages: List[str] = ['en'], use_gpu: bool = True):
        self.languages = languages
        self.use_gpu = use_gpu
        self.reader = None
        
    def initialize(self) -> bool:
        """Initialize OCR reader"""
        if not EASYOCR_AVAILABLE:
            logger.error("EasyOCR not available")
            return False
        
        try:
            self.reader = easyocr.Reader(
                self.languages,
                gpu=self.use_gpu,
                verbose=False
            )
            logger.info(f"OCR initialized for languages: {self.languages}")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize OCR: {e}")
            return False
    
    def detect(self, frame: np.ndarray) -> Dict[str, Any]:
        """Extract text from frame"""
        if not self.reader:
            return {"text_regions": []}
        
        try:
            results = self.reader.readtext(frame)
            
            text_regions = []
            for (bbox, text, confidence) in results:
                # bbox is list of 4 points
                points = [[int(p[0]), int(p[1])] for p in bbox]
                x_coords = [p[0] for p in points]
                y_coords = [p[1] for p in points]
                
                text_regions.append({
                    "text": text,
                    "confidence": confidence,
                    "bbox": {
                        "x1": min(x_coords),
                        "y1": min(y_coords),
                        "x2": max(x_coords),
                        "y2": max(y_coords)
                    },
                    "polygon": points
                })
            
            return {"text_regions": text_regions}
        except Exception as e:
            logger.error(f"OCR detection failed: {e}")
            return {"text_regions": []}
    
    def read_text(self, frame: np.ndarray, region: Optional[Tuple[int, int, int, int]] = None) -> str:
        """Read text from specific region"""
        if region:
            x1, y1, x2, y2 = region
            frame = frame[y1:y2, x1:x2]
        
        results = self.detect(frame)
        texts = [r["text"] for r in results.get("text_regions", []) if r["confidence"] > 0.5]
        return " ".join(texts)


class CompositeVisionEngine:
    """Combine multiple vision engines"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.engines: Dict[str, BaseVisionEngine] = {}
        self._initialize_engines()
        
    def _initialize_engines(self):
        """Initialize all configured vision engines"""
        # Template matcher (always available)
        template_config = self.config.get("template", {})
        self.engines["template"] = TemplateMatcher(
            templates_dir=template_config.get("templates_dir", "data/templates"),
            threshold=template_config.get("threshold", 0.75)
        )
        
        # YOLO detector (optional)
        if self.config.get("yolo", {}).get("enabled", False):
            yolo_engine = YOLODetector(
                model_path=self.config["yolo"].get("model_path"),
                confidence=self.config["yolo"].get("confidence", 0.5)
            )
            if yolo_engine.initialize():
                self.engines["yolo"] = yolo_engine
        
        # OCR (optional)
        if self.config.get("ocr", {}).get("enabled", False):
            ocr_config = self.config["ocr"]
            ocr_engine = OCREngine(
                languages=ocr_config.get("languages", ["en"]),
                use_gpu=ocr_config.get("use_gpu", True)
            )
            if ocr_engine.initialize():
                self.engines["ocr"] = ocr_engine
        
        logger.info(f"Initialized {len(self.engines)} vision engines: {list(self.engines.keys())}")
    
    def detect_all(self, frame: np.ndarray) -> Dict[str, Any]:
        """Run all enabled engines on frame"""
        results = {}
        
        for name, engine in self.engines.items():
            try:
                results[name] = engine.detect(frame)
            except Exception as e:
                logger.error(f"Engine {name} detection failed: {e}")
                results[name] = {"error": str(e)}
        
        return results
    
    def get_engine(self, name: str) -> Optional[BaseVisionEngine]:
        """Get specific vision engine"""
        return self.engines.get(name)
