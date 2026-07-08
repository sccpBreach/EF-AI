"""
Professional Input Controller for PC and Android
Supports keyboard/mouse, ADB touch, and macro recording
"""
import time
import random
from typing import Optional, Tuple, Dict, Any
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum

from ..utils import get_logger

logger = get_logger("controller")


class Button(str, Enum):
    """Game action buttons"""
    SHOOT = "shoot"
    PASS = "pass"
    THROUGH_BALL = "through_ball"
    CROSS = "cross"
    SPRINT = "sprint"
    SKILL_MOVE = "skill_move"
    TACKLE = "tackle"
    PRESS = "press"
    CLEARANCE = "clearance"
    GOALKEEPER_RUSH = "goalkeeper_rush"
    
    # Navigation
    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"
    CONFIRM = "confirm"
    BACK = "back"
    MENU = "menu"


@dataclass
class TouchEvent:
    """Touch event data"""
    x: int
    y: int
    action: str  # "down", "move", "up"
    duration: float = 0.0


class BaseInputController(ABC):
    """Abstract base class for input controllers"""
    
    @abstractmethod
    def press(self, button: Button, duration: float = 0.1) -> bool:
        pass
    
    @abstractmethod
    def swipe(self, start: Tuple[int, int], end: Tuple[int, int], 
              duration: float = 0.3) -> bool:
        pass
    
    @abstractmethod
    def tap(self, x: int, y: int, duration: float = 0.1) -> bool:
        pass


class PCInputController(BaseInputController):
    """Input controller for PC (emulator) using keyboard and mouse"""
    
    # Key mappings for FC Mobile
    KEY_MAP = {
        Button.SHOOT: "d",
        Button.PASS: "a",
        Button.THROUGH_BALL: "w",
        Button.CROSS: "s",
        Button.SPRINT: "shift",
        Button.SKILL_MOVE: "f",
        Button.TACKLE: "q",
        Button.PRESS: "e",
        Button.CLEARANCE: "space",
        Button.GOALKEEPER_RUSH: "z",
        
        Button.UP: "up",
        Button.DOWN: "down",
        Button.LEFT: "left",
        Button.RIGHT: "right",
        Button.CONFIRM: "enter",
        Button.BACK: "esc",
        Button.MENU: "tab"
    }
    
    def __init__(self, window_title: Optional[str] = None):
        self.window_title = window_title
        self._focus_window()
        logger.info("PC Input Controller initialized")
    
    def _focus_window(self):
        """Focus the game window"""
        if not self.window_title:
            return
        
        try:
            import pyautogui
            # Note: Full window focusing may require additional libraries
            logger.debug(f"Window focus requested for: {self.window_title}")
        except Exception as e:
            logger.warning(f"Could not focus window: {e}")
    
    def press(self, button: Button, duration: float = 0.1) -> bool:
        """Press a button"""
        try:
            import pyautogui
            
            key = self.KEY_MAP.get(button)
            if not key:
                logger.error(f"Unknown button: {button}")
                return False
            
            # Add human-like variation
            actual_duration = duration + random.uniform(-0.02, 0.02)
            
            pyautogui.keyDown(key)
            time.sleep(max(0.01, actual_duration))
            pyautogui.keyUp(key)
            
            logger.debug(f"Pressed {button.value} ({key}) for {actual_duration:.3f}s")
            return True
        except Exception as e:
            logger.error(f"Failed to press {button}: {e}")
            return False
    
    def tap(self, x: int, y: int, duration: float = 0.1) -> bool:
        """Tap at coordinates"""
        try:
            import pyautogui
            
            # Add slight randomization for human-like behavior
            offset_x = random.randint(-2, 2)
            offset_y = random.randint(-2, 2)
            
            pyautogui.click(x + offset_x, y + offset_y)
            time.sleep(duration)
            
            logger.debug(f"Tapped at ({x}, {y})")
            return True
        except Exception as e:
            logger.error(f"Failed to tap at ({x}, {y}): {e}")
            return False
    
    def swipe(self, start: Tuple[int, int], end: Tuple[int, int], 
              duration: float = 0.3) -> bool:
        """Swipe from start to end"""
        try:
            import pyautogui
            
            pyautogui.moveTo(start[0], start[1])
            pyautogui.mouseDown()
            
            # Smooth swipe with multiple points
            steps = max(5, int(duration * 30))
            for i in range(steps + 1):
                t = i / steps
                x = int(start[0] + (end[0] - start[0]) * t)
                y = int(start[1] + (end[1] - start[1]) * t)
                pyautogui.moveTo(x, y)
                time.sleep(duration / steps)
            
            pyautogui.mouseUp()
            
            logger.debug(f"Swiped from {start} to {end}")
            return True
        except Exception as e:
            logger.error(f"Failed to swipe: {e}")
            return False
    
    def hold_joystick(self, direction: Tuple[float, float], duration: float = 0.5) -> bool:
        """Hold virtual joystick in a direction"""
        try:
            import pyautogui
            
            # Map direction to arrow keys or WASD
            dx, dy = direction
            
            keys_pressed = []
            if dx > 0.3:
                keys_pressed.append("right")
            elif dx < -0.3:
                keys_pressed.append("left")
            
            if dy > 0.3:
                keys_pressed.append("down")
            elif dy < -0.3:
                keys_pressed.append("up")
            
            for key in keys_pressed:
                pyautogui.keyDown(key)
            
            time.sleep(duration)
            
            for key in keys_pressed:
                pyautogui.keyUp(key)
            
            return True
        except Exception as e:
            logger.error(f"Failed to hold joystick: {e}")
            return False


class AndroidInputController(BaseInputController):
    """Input controller for Android device via ADB"""
    
    # Touch event codes
    TOUCH_DOWN = 0
    TOUCH_UP = 1
    TOUCH_MOVE = 2
    
    def __init__(self, device_id: str):
        self.device_id = device_id
        self.device = None
        self._connect()
    
    def _connect(self):
        """Connect to ADB device"""
        try:
            from adb_shell.adb_device import AdbDeviceTcp
            from adb_shell.auth.keygen import keygen, RSAKeyPair
            from pathlib import Path
            
            key_path = Path("adb_keys")
            if not key_path.exists():
                priv_key, pub_key = keygen(key_path)
                key_pair = RSAKeyPair(priv_key, pub_key)
            else:
                priv_key, pub_key = keygen(key_path)
                key_pair = RSAKeyPair(priv_key, pub_key)
            
            self.device = AdbDeviceTcp(self.device_id)
            self.device.connect(rsa_keys=[key_pair], auth_timeout_s=5.0)
            
            logger.info(f"Connected to Android device: {self.device_id}")
        except Exception as e:
            logger.error(f"Failed to connect to device: {e}")
    
    def _send_adb_command(self, command: str) -> Optional[str]:
        """Send ADB shell command"""
        if not self.device:
            return None
        
        try:
            result = self.device.shell(command)
            return result
        except Exception as e:
            logger.error(f"ADB command failed: {e}")
            return None
    
    def press(self, button: Button, duration: float = 0.1) -> bool:
        """Press a button using ADB input"""
        # Map buttons to keycodes
        keycode_map = {
            Button.SHOOT: "KEYCODE_D",
            Button.PASS: "KEYCODE_A",
            Button.THROUGH_BALL: "KEYCODE_W",
            Button.CROSS: "KEYCODE_S",
            Button.SPRINT: "KEYCODE_SHIFT_LEFT",
            Button.TACKLE: "KEYCODE_Q",
            Button.CONFIRM: "KEYCODE_ENTER",
            Button.BACK: "KEYCODE_BACK",
            Button.MENU: "KEYCODE_MENU"
        }
        
        keycode = keycode_map.get(button)
        if not keycode:
            logger.error(f"Unknown button: {button}")
            return False
        
        self._send_adb_command(f"input keyevent {keycode}")
        time.sleep(duration)
        
        logger.debug(f"Pressed {button.value}")
        return True
    
    def tap(self, x: int, y: int, duration: float = 0.1) -> bool:
        """Tap at coordinates"""
        self._send_adb_command(f"input tap {x} {y}")
        time.sleep(duration)
        
        logger.debug(f"Tapped at ({x}, {y})")
        return True
    
    def swipe(self, start: Tuple[int, int], end: Tuple[int, int], 
              duration: float = 0.3) -> bool:
        """Swipe from start to end"""
        self._send_adb_command(
            f"input swipe {start[0]} {start[1]} {end[0]} {end[1]} {int(duration * 1000)}"
        )
        
        logger.debug(f"Swiped from {start} to {end}")
        return True


class MacroRecorder:
    """Record and playback input macros"""
    
    def __init__(self, controller: BaseInputController):
        self.controller = controller
        self.recording = False
        self.events: list = []
        self.start_time: float = 0
    
    def start_recording(self):
        """Start recording macro"""
        self.recording = True
        self.events = []
        self.start_time = time.time()
        logger.info("Started macro recording")
    
    def stop_recording(self):
        """Stop recording macro"""
        self.recording = False
        logger.info(f"Stopped macro recording. {len(self.events)} events recorded.")
        return self.events
    
    def record_event(self, event_type: str, **kwargs):
        """Record an event"""
        if not self.recording:
            return
        
        timestamp = time.time() - self.start_time
        self.events.append({
            "timestamp": timestamp,
            "type": event_type,
            "data": kwargs
        })
    
    def playback(self, speed: float = 1.0, loop: int = 1) -> bool:
        """Playback recorded macro"""
        if not self.events:
            logger.warning("No events to playback")
            return False
        
        for iteration in range(loop):
            logger.info(f"Playing back macro (iteration {iteration + 1}/{loop})")
            
            for i, event in enumerate(self.events):
                delay = event["timestamp"] / speed
                
                # Wait until timestamp
                if i > 0:
                    prev_time = self.events[i-1]["timestamp"] / speed
                    sleep_time = delay - prev_time
                    if sleep_time > 0:
                        time.sleep(sleep_time)
                
                # Execute event
                if event["type"] == "press":
                    self.controller.press(event["data"]["button"])
                elif event["type"] == "tap":
                    self.controller.tap(event["data"]["x"], event["data"]["y"])
                elif event["type"] == "swipe":
                    self.controller.swipe(
                        event["data"]["start"],
                        event["data"]["end"],
                        event["data"].get("duration", 0.3)
                    )
            
            if loop > 1 and iteration < loop - 1:
                time.sleep(1.0)
        
        logger.info("Macro playback completed")
        return True


class InputManager:
    """Manage input based on platform"""
    
    def __init__(self, mode: str = "pc", **kwargs):
        self.mode = mode
        self.controller: Optional[BaseInputController] = None
        self.macro_recorder: Optional[MacroRecorder] = None
        self._initialize(mode, **kwargs)
    
    def _initialize(self, mode: str, **kwargs):
        """Initialize appropriate controller"""
        if mode == "pc":
            self.controller = PCInputController(
                window_title=kwargs.get("window_title")
            )
        elif mode == "android":
            device_id = kwargs.get("device_id")
            if not device_id:
                raise ValueError("device_id required for Android mode")
            self.controller = AndroidInputController(device_id=device_id)
        else:
            raise ValueError(f"Unknown input mode: {mode}")
        
        self.macro_recorder = MacroRecorder(self.controller)
        logger.info(f"Input Manager initialized for {mode} mode")
    
    def press(self, button: Button, duration: float = 0.1) -> bool:
        """Press a button"""
        if not self.controller:
            return False
        return self.controller.press(button, duration)
    
    def tap(self, x: int, y: int, duration: float = 0.1) -> bool:
        """Tap at coordinates"""
        if not self.controller:
            return False
        return self.controller.tap(x, y, duration)
    
    def swipe(self, start: Tuple[int, int], end: Tuple[int, int], 
              duration: float = 0.3) -> bool:
        """Swipe from start to end"""
        if not self.controller:
            return False
        return self.controller.swipe(start, end, duration)
    
    def start_macro(self):
        """Start recording macro"""
        self.macro_recorder.start_recording()
    
    def stop_macro(self):
        """Stop recording macro"""
        return self.macro_recorder.stop_recording()
    
    def play_macro(self, events: list, speed: float = 1.0):
        """Play recorded macro"""
        # Create temporary recorder with events
        temp_recorder = MacroRecorder(self.controller)
        temp_recorder.events = events
        return temp_recorder.playback(speed=speed)
