"""
Input Controller
Mengontrol input device (touch, keyboard, mouse) untuk automasi
Support untuk ADB (Android) dan direct input (PC emulator)
"""

import pyautogui
import time
from typing import Optional, Tuple
import logging

try:
    from adb_shell.adb_device import AdbDeviceUsb
    from adb_shell.handle.usb_handle import UsbHandle
    ADB_AVAILABLE = True
except ImportError:
    ADB_AVAILABLE = False

logger = logging.getLogger(__name__)


class InputController:
    """
    Controller untuk input automation
    Support mode: PC (emulator) dan Android (ADB)
    """
    
    def __init__(self, mode: str = 'pc', adb_device: Optional[str] = None):
        """
        Args:
            mode: 'pc' untuk emulator, 'android' untuk device fisik
            adb_device: Device ID untuk ADB connection
        """
        self.mode = mode
        self.adb_device = None
        self.connected = False
        
        if mode == 'android':
            if not ADB_AVAILABLE:
                logger.warning("ADB not available, falling back to PC mode")
                self.mode = 'pc'
            elif adb_device:
                self._connect_adb(adb_device)
        
        # Set pyautogui settings
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.1
        
        logger.info(f"InputController initialized in {mode} mode")
    
    def _connect_adb(self, device_id: str):
        """Connect ke Android device via ADB"""
        try:
            # Implementasi ADB connection bisa ditambahkan disini
            logger.info(f"ADB connection requested for: {device_id}")
            self.connected = True
        except Exception as e:
            logger.error(f"ADB connection failed: {e}")
            self.connected = False
    
    def click(self, x: int, y: int, duration: float = 0.1):
        """
        Click pada koordinat tertentu
        """
        try:
            if self.mode == 'pc':
                pyautogui.click(x, y, duration=duration)
            else:
                # ADB tap command
                self._adb_tap(x, y)
            
            logger.debug(f"Clicked at ({x}, {y})")
            time.sleep(duration)
            return True
            
        except Exception as e:
            logger.error(f"Click failed: {e}")
            return False
    
    def double_click(self, x: int, y: int):
        """
        Double click pada koordinat tertentu
        """
        try:
            if self.mode == 'pc':
                pyautogui.doubleClick(x, y)
            else:
                # ADB double tap
                self._adb_tap(x, y)
                time.sleep(0.1)
                self._adb_tap(x, y)
            
            logger.debug(f"Double clicked at ({x}, {y})")
            return True
            
        except Exception as e:
            logger.error(f"Double click failed: {e}")
            return False
    
    def swipe(self, start_x: int, start_y: int, end_x: int, end_y: int, 
              duration: float = 0.5):
        """
        Swipe dari start ke end coordinates
        """
        try:
            if self.mode == 'pc':
                pyautogui.moveTo(start_x, start_y)
                pyautogui.dragTo(end_x, end_y, duration=duration, button='left')
            else:
                # ADB swipe command
                self._adb_swipe(start_x, start_y, end_x, end_y, duration)
            
            logger.debug(f"Swiped from ({start_x}, {start_y}) to ({end_x}, {end_y})")
            return True
            
        except Exception as e:
            logger.error(f"Swipe failed: {e}")
            return False
    
    def press_key(self, key: str, presses: int = 1, interval: float = 0.1):
        """
        Press keyboard key
        """
        try:
            if self.mode == 'pc':
                pyautogui.press(key, presses=presses, interval=interval)
            else:
                # Map keyboard keys ke ADB commands jika perlu
                logger.warning("Keyboard input not supported in Android mode")
                return False
            
            logger.debug(f"Pressed key: {key}")
            return True
            
        except Exception as e:
            logger.error(f"Key press failed: {e}")
            return False
    
    def scroll(self, clicks: int, x: Optional[int] = None, y: Optional[int] = None):
        """
        Scroll mouse wheel
        """
        try:
            if self.mode == 'pc':
                if x is not None and y is not None:
                    pyautogui.moveTo(x, y)
                pyautogui.scroll(clicks)
            else:
                # ADB swipe vertical untuk scroll
                center_x = 540  # Default untuk 1080p
                if x:
                    center_x = x
                if y:
                    center_y = y
                else:
                    center_y = 960
                
                if clicks > 0:
                    self._adb_swipe(center_x, center_y + 300, center_x, center_y - 300, 0.3)
                else:
                    self._adb_swipe(center_x, center_y - 300, center_x, center_y + 300, 0.3)
            
            logger.debug(f"Scrolled: {clicks}")
            return True
            
        except Exception as e:
            logger.error(f"Scroll failed: {e}")
            return False
    
    def _adb_tap(self, x: int, y: int):
        """ADB tap implementation"""
        # Placeholder untuk ADB tap
        logger.debug(f"ADB tap at ({x}, {y})")
    
    def _adb_swipe(self, start_x: int, start_y: int, end_x: int, end_y: int, 
                   duration: float = 0.5):
        """ADB swipe implementation"""
        # Placeholder untuk ADB swipe
        logger.debug(f"ADB swipe from ({start_x}, {start_y}) to ({end_x}, {end_y})")
    
    def get_position(self) -> Tuple[int, int]:
        """
        Get current mouse position
        """
        if self.mode == 'pc':
            pos = pyautogui.position()
            return (pos.x, pos.y)
        return (0, 0)
    
    def move_to(self, x: int, y: int, duration: float = 0.2):
        """
        Move mouse to position without clicking
        """
        try:
            if self.mode == 'pc':
                pyautogui.moveTo(x, y, duration=duration)
            logger.debug(f"Moved to ({x}, {y})")
            return True
        except Exception as e:
            logger.error(f"Move failed: {e}")
            return False
