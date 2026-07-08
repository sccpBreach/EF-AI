"""
Screen capture module for different platforms
"""
import cv2
import numpy as np
from typing import Optional, Tuple
from abc import ABC, abstractmethod
import time
from ..utils import get_logger

logger = get_logger("capture")


class BaseScreenCapture(ABC):
    """Abstract base class for screen capture"""
    
    @abstractmethod
    def capture(self) -> np.ndarray:
        pass
    
    @abstractmethod
    def initialize(self) -> bool:
        pass


class PCSCapture(BaseScreenCapture):
    """Screen capture for PC using mss (fast) or pyautogui"""
    
    def __init__(self, region: Optional[Tuple[int, int, int, int]] = None, 
                 window_title: Optional[str] = None):
        self.region = region
        self.window_title = window_title
        self.mss = None
        self.monitor = None
        
        try:
            import mss
            self.mss = mss.mss()
            logger.debug("MSS library available for fast screen capture")
        except ImportError:
            logger.warning("MSS not available, falling back to pyautogui")
    
    def initialize(self) -> bool:
        """Initialize screen capture"""
        if self.mss and self.region:
            # Define monitor region
            self.monitor = {
                "left": self.region[0],
                "top": self.region[1],
                "width": self.region[2],
                "height": self.region[3]
            }
            logger.info(f"PC capture initialized for region: {self.region}")
        elif self.window_title:
            logger.info(f"PC capture initialized for window: {self.window_title}")
        else:
            logger.info("PC capture initialized for full screen")
        
        return True
    
    def capture(self) -> np.ndarray:
        """Capture screen"""
        if self.mss:
            return self._capture_mss()
        else:
            return self._capture_pyautogui()
    
    def _capture_mss(self) -> np.ndarray:
        """Fast capture using mss"""
        import mss
        
        try:
            with mss.mss() as sct:
                if self.monitor:
                    screenshot = sct.grab(self.monitor)
                else:
                    # Full screen - first monitor
                    monitor = sct.monitors[1]
                    screenshot = sct.grab(monitor)
                
                # Convert to numpy array
                frame = np.array(screenshot)
                # Convert BGRA to BGR
                frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                return frame
        except Exception as e:
            logger.error(f"MSS capture failed: {e}")
            return self._capture_pyautogui()
    
    def _capture_pyautogui(self) -> np.ndarray:
        """Fallback capture using pyautogui"""
        import pyautogui
        
        try:
            if self.region:
                screenshot = pyautogui.screenshot(region=self.region)
            else:
                screenshot = pyautogui.screenshot()
            
            # Convert to numpy array
            frame = np.array(screenshot)
            # Convert RGB to BGR
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            return frame
        except Exception as e:
            logger.error(f"PyAutoGUI capture failed: {e}")
            # Return black frame as fallback
            return np.zeros((720, 1280, 3), dtype=np.uint8)


class AndroidCapture(BaseScreenCapture):
    """Screen capture for Android using ADB"""
    
    def __init__(self, device_id: str, use_scrcpy: bool = False):
        self.device_id = device_id
        self.use_scrcpy = use_scrcpy
        self.adb = None
        
    def initialize(self) -> bool:
        """Initialize ADB connection"""
        try:
            from adb_shell.adb_device import AdbDeviceTcp, AdbDeviceUsb
            from adb_shell.auth.keygen import keygen, RSAKeyPair
            from pathlib import Path
            
            # Generate or load ADB keys
            key_path = Path("adb_keys")
            if not key_path.exists():
                priv_key, pub_key = keygen(key_path)
                key_pair = RSAKeyPair(priv_key, pub_key)
            else:
                priv_key, pub_key = keygen(key_path)
                key_pair = RSAKeyPair(priv_key, pub_key)
            
            # Connect to device
            self.device = AdbDeviceTcp(self.device_id)
            self.device.connect(rsa_keys=[key_pair], auth_timeout_s=5.0)
            
            logger.info(f"Android capture initialized for device: {self.device_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize ADB: {e}")
            return False
    
    def capture(self) -> np.ndarray:
        """Capture screen from Android device"""
        if not self.adb:
            return np.zeros((720, 1280, 3), dtype=np.uint8)
        
        try:
            # Get screenshot via ADB
            screenshot = self.device.screencap()
            frame = cv2.imdecode(np.frombuffer(screenshot, np.uint8), cv2.IMREAD_COLOR)
            return frame
        except Exception as e:
            logger.error(f"Android capture failed: {e}")
            return np.zeros((720, 1280, 3), dtype=np.uint8)


class ScreenCaptureManager:
    """Manage screen capture based on platform"""
    
    def __init__(self, mode: str = "pc", **kwargs):
        self.mode = mode
        self.capture: Optional[BaseScreenCapture] = None
        self._initialize(mode, **kwargs)
    
    def _initialize(self, mode: str, **kwargs):
        """Initialize appropriate capture method"""
        if mode == "pc":
            self.capture = PCSCapture(
                region=kwargs.get("region"),
                window_title=kwargs.get("window_title")
            )
        elif mode == "android":
            device_id = kwargs.get("device_id")
            if not device_id:
                raise ValueError("device_id required for Android capture")
            self.capture = AndroidCapture(
                device_id=device_id,
                use_scrcpy=kwargs.get("use_scrcpy", False)
            )
        else:
            raise ValueError(f"Unknown capture mode: {mode}")
        
        if not self.capture.initialize():
            logger.error("Failed to initialize screen capture")
    
    def capture(self) -> np.ndarray:
        """Capture current screen"""
        if not self.capture:
            raise RuntimeError("Screen capture not initialized")
        return self.capture.capture()
    
    def capture_async(self, callback=None):
        """Non-blocking capture with callback"""
        import threading
        
        def capture_thread():
            frame = self.capture()
            if callback:
                callback(frame)
            return frame
        
        thread = threading.Thread(target=capture_thread)
        thread.start()
        return thread
