"""
Core Bot Engine - Main orchestrator for FC Mobile automation
"""
import asyncio
import time
from typing import Optional, Dict, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

from ..config import BotConfig, ConfigManager
from ..utils import get_logger, get_monitor, PerformanceMetrics
from ..vision import CompositeVisionEngine, ScreenCaptureManager
from ..controllers import InputManager, Button


class BotState(str, Enum):
    """Bot operational states"""
    IDLE = "idle"
    INITIALIZING = "initializing"
    RUNNING = "running"
    PAUSED = "paused"
    STOPPING = "stopping"
    ERROR = "error"


class GamePhase(str, Enum):
    """Game phases"""
    MENU = "menu"
    MATCHmaking = "matchmaking"
    IN_GAME = "in_game"
    POST_MATCH = "post_match"
    EVENT = "event"


@dataclass
class BotStatistics:
    """Bot runtime statistics"""
    start_time: Optional[datetime] = None
    matches_completed: int = 0
    matches_won: int = 0
    goals_scored: int = 0
    goals_conceded: int = 0
    total_actions: int = 0
    errors: int = 0
    uptime_seconds: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "matches_completed": self.matches_completed,
            "matches_won": self.matches_won,
            "win_rate": round(self.matches_won / max(1, self.matches_completed) * 100, 2),
            "goals_scored": self.goals_scored,
            "goals_conceded": self.goals_conceded,
            "goal_difference": self.goals_scored - self.goals_conceded,
            "total_actions": self.total_actions,
            "errors": self.errors,
            "uptime_minutes": round(self.uptime_seconds / 60, 2)
        }


@dataclass
class TaskResult:
    """Result of a task execution"""
    success: bool
    message: str = ""
    data: Optional[Dict[str, Any]] = None


class FCMobileBot:
    """
    Professional FC Mobile Automation Bot
    
    Features:
    - Multi-platform support (PC/Android)
    - Computer vision-based decision making
    - Real-time performance monitoring
    - Extensible task system
    - Error handling and recovery
    """
    
    def __init__(self, config: Optional[BotConfig] = None):
        self.config = config or BotConfig()
        self.logger = get_logger("bot")
        self.monitor = get_monitor()
        
        # Core components
        self.state = BotState.IDLE
        self.phase = GamePhase.MENU
        self.statistics = BotStatistics()
        
        # Managers (initialized in setup)
        self.vision_engine: Optional[CompositeVisionEngine] = None
        self.screen_capture: Optional[ScreenCaptureManager] = None
        self.input_manager: Optional[InputManager] = None
        
        # Task registry
        self.tasks: Dict[str, Callable] = {}
        self.current_task: Optional[str] = None
        
        # Event handlers
        self.event_handlers: Dict[str, list] = {}
        
        # Control flags
        self._stop_requested = False
        self._pause_requested = False
        
        self.logger.info("FC Mobile Bot initialized")
    
    async def initialize(self) -> bool:
        """Initialize all bot components"""
        self.state = BotState.INITIALIZING
        self.logger.info("Initializing bot components...")
        
        try:
            # Initialize screen capture
            self.screen_capture = ScreenCaptureManager(
                mode=self.config.input_mode.value,
                window_title=self.config.window_title,
                device_id=self.config.adb_device
            )
            self.logger.debug("Screen capture initialized")
            
            # Initialize vision engine
            vision_config = {
                "template": {
                    "templates_dir": self.config.vision.custom_templates_dir,
                    "threshold": self.config.vision.template_match_threshold
                },
                "yolo": {
                    "enabled": bool(self.config.vision.yolo_model_path),
                    "model_path": self.config.vision.yolo_model_path
                },
                "ocr": {
                    "enabled": True,
                    "languages": [self.config.vision.ocr_lang],
                    "use_gpu": self.config.vision.use_gpu
                }
            }
            self.vision_engine = CompositeVisionEngine(vision_config)
            self.logger.debug("Vision engine initialized")
            
            # Initialize input manager
            self.input_manager = InputManager(
                mode=self.config.input_mode.value,
                window_title=self.config.window_title,
                device_id=self.config.adb_device
            )
            self.logger.debug("Input manager initialized")
            
            # Register default tasks
            self._register_default_tasks()
            
            self.state = BotState.IDLE
            self.logger.info("Bot initialization completed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Initialization failed: {e}", exc_info=True)
            self.state = BotState.ERROR
            return False
    
    def _register_default_tasks(self):
        """Register default automation tasks"""
        # These would be implemented in the tasks module
        self.tasks["match"] = self._task_play_match
        self.tasks["daily_quests"] = self._task_daily_quests
        self.tasks["menu_navigation"] = self._task_menu_navigation
        self.logger.debug(f"Registered {len(self.tasks)} default tasks")
    
    async def start(self, task_name: str = "match", iterations: int = 1) -> BotStatistics:
        """Start the bot with specified task"""
        if self.state != BotState.IDLE:
            self.logger.warning(f"Cannot start bot in state: {self.state}")
            return self.statistics
        
        if task_name not in self.tasks:
            self.logger.error(f"Unknown task: {task_name}")
            return self.statistics
        
        self.state = BotState.RUNNING
        self.statistics.start_time = datetime.now()
        self.logger.info(f"Starting bot with task '{task_name}' ({iterations} iterations)")
        
        try:
            for i in range(iterations):
                if self._stop_requested:
                    self.logger.info("Stop requested, exiting...")
                    break
                
                if self._pause_requested:
                    await self._wait_while_paused()
                
                self.logger.info(f"Iteration {i+1}/{iterations}")
                result = await self.tasks[task_name]()
                
                if not result.success:
                    self.statistics.errors += 1
                    self.logger.warning(f"Task failed: {result.message}")
                    
                    if self.config.tasks.stop_on_error:
                        break
                
                # Small delay between iterations
                if i < iterations - 1:
                    await asyncio.sleep(2.0)
            
        except Exception as e:
            self.logger.error(f"Bot error: {e}", exc_info=True)
            self.statistics.errors += 1
            self.state = BotState.ERROR
        finally:
            self._cleanup()
        
        return self.statistics
    
    async def _task_play_match(self) -> TaskResult:
        """Execute a match task"""
        self.logger.info("Starting match task...")
        
        # Navigate to match screen (placeholder)
        nav_result = await self._task_menu_navigation()
        if not nav_result.success:
            return nav_result
        
        # Start matchmaking
        await self._start_matchmaking()
        
        # Wait for match to load
        await asyncio.sleep(5.0)
        
        # In-game automation
        in_game_result = await self._run_in_game_loop()
        
        # Post-match handling
        await self._handle_post_match()
        
        self.statistics.matches_completed += 1
        
        return TaskResult(success=True, message="Match completed")
    
    async def _task_daily_quests(self) -> TaskResult:
        """Complete daily quests"""
        self.logger.info("Starting daily quests task...")
        # Implementation would navigate through daily quest screens
        return TaskResult(success=True, message="Daily quests completed")
    
    async def _task_menu_navigation(self) -> TaskResult:
        """Navigate through game menus"""
        self.logger.debug("Navigating menus...")
        # Implementation would use vision to detect current screen and navigate
        return TaskResult(success=True, message="Navigation completed")
    
    async def _start_matchmaking(self):
        """Start matchmaking process"""
        self.phase = GamePhase.MATCHmaking
        self.logger.info("Starting matchmaking...")
        
        # Click matchmaking button
        if self.input_manager:
            # This would use actual coordinates from vision detection
            self.input_manager.tap(960, 540)
        
        # Wait for match to be found
        await asyncio.sleep(3.0)
    
    async def _run_in_game_loop(self) -> TaskResult:
        """Main in-game automation loop"""
        self.phase = GamePhase.IN_GAME
        self.logger.info("Starting in-game automation...")
        
        frame_count = 0
        start_time = time.time()
        
        while not self._stop_requested and self.phase == GamePhase.IN_GAME:
            frame_start = time.time()
            
            with self.monitor.measure_frame():
                # Capture screen
                frame = self.screen_capture.capture()
                
                # Analyze frame
                vision_data = self.vision_engine.detect_all(frame)
                
                # Make decisions based on vision data
                await self._process_game_frame(frame, vision_data)
                
                frame_count += 1
            
            # Maintain target FPS
            elapsed = time.time() - frame_start
            target_frame_time = 1.0 / self.config.vision.screen_capture_fps
            if elapsed < target_frame_time:
                await asyncio.sleep(target_frame_time - elapsed)
        
        duration = time.time() - start_time
        self.logger.info(f"In-game loop ran for {duration:.1f}s ({frame_count} frames)")
        
        return TaskResult(success=True, message=f"Processed {frame_count} frames")
    
    async def _process_game_frame(self, frame, vision_data: Dict[str, Any]):
        """Process a single game frame and take action"""
        # This is where the AI decision-making happens
        # Would analyze possession, player positions, etc.
        pass
    
    async def _handle_post_match(self):
        """Handle post-match screens"""
        self.phase = GamePhase.POST_MATCH
        self.logger.info("Handling post-match screens...")
        
        # Click through results screens
        if self.input_manager:
            for _ in range(3):
                self.input_manager.tap(960, 540)
                await asyncio.sleep(1.0)
        
        self.phase = GamePhase.MENU
    
    async def _wait_while_paused(self):
        """Wait while bot is paused"""
        while self._pause_requested:
            await asyncio.sleep(0.5)
    
    def _cleanup(self):
        """Cleanup resources"""
        self.state = BotState.IDLE
        self._stop_requested = False
        self._pause_requested = False
        
        # Update statistics
        if self.statistics.start_time:
            self.statistics.uptime_seconds = (
                datetime.now() - self.statistics.start_time
            ).total_seconds()
        
        perf_metrics = self.monitor.get_metrics()
        self.statistics.total_actions = perf_metrics.actions_per_minute
        
        self.logger.info("Bot cleanup completed")
    
    def stop(self):
        """Request bot to stop"""
        self.logger.info("Stop requested")
        self._stop_requested = True
    
    def pause(self):
        """Pause bot execution"""
        self._pause_requested = True
        self.state = BotState.PAUSED
        self.logger.info("Bot paused")
    
    def resume(self):
        """Resume bot execution"""
        self._pause_requested = False
        self.state = BotState.RUNNING
        self.logger.info("Bot resumed")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get current bot statistics"""
        stats = self.statistics.to_dict()
        stats["performance"] = self.monitor.get_metrics().to_dict()
        stats["state"] = self.state.value
        stats["phase"] = self.phase.value
        return stats
    
    def on_event(self, event_name: str, handler: Callable):
        """Register event handler"""
        if event_name not in self.event_handlers:
            self.event_handlers[event_name] = []
        self.event_handlers[event_name].append(handler)
    
    def _emit_event(self, event_name: str, *args, **kwargs):
        """Emit event to all registered handlers"""
        if event_name in self.event_handlers:
            for handler in self.event_handlers[event_name]:
                try:
                    handler(*args, **kwargs)
                except Exception as e:
                    self.logger.error(f"Event handler error: {e}")
