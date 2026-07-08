"""
Base Task Class
Abstract base class untuk semua automated tasks
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class BaseTask(ABC):
    """
    Abstract base class untuk semua tasks
    Setiap task harus implement method-method berikut
    """
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.running = False
        self.progress = 0
        logger.info(f"Task initialized: {name}")
    
    @abstractmethod
    def execute(self) -> bool:
        """
        Execute the task
        Returns True jika sukses, False jika gagal
        """
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """Return task name"""
        return self.name
    
    def on_start(self):
        """Called when task starts"""
        self.running = True
        self.progress = 0
        logger.info(f"Task started: {self.name}")
    
    def on_complete(self, success: bool):
        """Called when task completes"""
        self.running = False
        self.progress = 100 if success else self.progress
        status = "completed" if success else "failed"
        logger.info(f"Task {status}: {self.name}")
    
    def update_progress(self, percent: int):
        """Update task progress (0-100)"""
        self.progress = max(0, min(100, percent))
        logger.debug(f"Task {self.name} progress: {self.progress}%")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current task status"""
        return {
            "name": self.name,
            "description": self.description,
            "running": self.running,
            "progress": self.progress
        }
    
    def cancel(self):
        """Cancel the task"""
        self.running = False
        logger.info(f"Task cancelled: {self.name}")
