"""
Core Engine untuk FC Mobile Bot
Mengelola lifecycle bot, task scheduling, dan state management
"""

import logging
import time
from typing import Optional, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class BotState:
    """Enum-like class untuk bot states"""
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    STOPPED = "stopped"
    ERROR = "error"


class CoreEngine:
    """
    Engine inti yang mengelola semua aspek bot automation
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.state = BotState.IDLE
        self.current_task = None
        self.start_time = None
        self.stats = {
            "tasks_completed": 0,
            "errors": 0,
            "uptime_seconds": 0
        }
        logger.info("CoreEngine initialized")
    
    def start(self) -> bool:
        """Start the bot engine"""
        try:
            if self.state == BotState.RUNNING:
                logger.warning("Bot already running")
                return False
            
            self.state = BotState.RUNNING
            self.start_time = datetime.now()
            logger.info("Bot engine started")
            return True
        except Exception as e:
            logger.error(f"Failed to start engine: {e}")
            self.state = BotState.ERROR
            return False
    
    def stop(self) -> bool:
        """Stop the bot engine"""
        try:
            self.state = BotState.STOPPED
            self._update_stats()
            logger.info("Bot engine stopped")
            return True
        except Exception as e:
            logger.error(f"Failed to stop engine: {e}")
            return False
    
    def pause(self) -> bool:
        """Pause the bot"""
        if self.state == BotState.RUNNING:
            self.state = BotState.PAUSED
            logger.info("Bot paused")
            return True
        return False
    
    def resume(self) -> bool:
        """Resume the bot"""
        if self.state == BotState.PAUSED:
            self.state = BotState.RUNNING
            logger.info("Bot resumed")
            return True
        return False
    
    def _update_stats(self):
        """Update runtime statistics"""
        if self.start_time:
            delta = datetime.now() - self.start_time
            self.stats["uptime_seconds"] = delta.total_seconds()
    
    def get_status(self) -> Dict[str, Any]:
        """Get current bot status"""
        self._update_stats()
        return {
            "state": self.state,
            "current_task": self.current_task,
            "stats": self.stats,
            "start_time": str(self.start_time) if self.start_time else None
        }
    
    def execute_task(self, task) -> bool:
        """Execute a single task"""
        try:
            if self.state != BotState.RUNNING:
                logger.warning("Cannot execute task: bot not running")
                return False
            
            self.current_task = task.get_name()
            logger.info(f"Executing task: {self.current_task}")
            
            success = task.execute()
            
            if success:
                self.stats["tasks_completed"] += 1
                logger.info(f"Task completed: {self.current_task}")
            else:
                self.stats["errors"] += 1
                logger.error(f"Task failed: {self.current_task}")
            
            self.current_task = None
            return success
            
        except Exception as e:
            logger.error(f"Task execution error: {e}")
            self.stats["errors"] += 1
            self.current_task = None
            return False
