"""
Professional logging system with rotation and multiple handlers
"""
from loguru import logger
from pathlib import Path
from typing import Optional
import sys


class LoggerSetup:
    """Configure professional logging for the bot"""
    
    def __init__(self, log_dir: str = "logs", level: str = "INFO", 
                 rotation: str = "1 day", retention: str = "7 days"):
        self.log_dir = Path(log_dir)
        self.level = level
        self.rotation = rotation
        self.retention = retention
        
    def setup(self) -> None:
        """Initialize logging configuration"""
        # Remove default handler
        logger.remove()
        
        # Console handler with color
        logger.add(
            sys.stderr,
            level=self.level,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            colorize=True
        )
        
        # File handler with rotation
        if self.log_dir:
            self.log_dir.mkdir(parents=True, exist_ok=True)
            
            # General log file
            logger.add(
                self.log_dir / "bot_{time:YYYY-MM-DD}.log",
                level=self.level,
                rotation=self.rotation,
                retention=self.retention,
                format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
                backtrace=True,
                diagnose=True
            )
            
            # Error-only log file
            logger.add(
                self.log_dir / "errors_{time:YYYY-MM-DD}.log",
                level="ERROR",
                rotation=self.rotation,
                retention=self.retention,
                format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
                backtrace=True,
                diagnose=True
            )
            
            # Performance log file
            logger.add(
                self.log_dir / "performance_{time:YYYY-MM-DD}.log",
                level="DEBUG",
                rotation=self.rotation,
                retention=self.retention,
                filter=lambda record: "performance" in record["extra"]
            )
        
        logger.info("Logger initialized successfully")
    
    def get_logger(self, name: Optional[str] = None):
        """Get a logger instance with optional custom name"""
        if name:
            return logger.bind(name=name)
        return logger


# Global logger instance
def get_logger(name: Optional[str] = None):
    """Get configured logger instance"""
    return LoggerSetup().get_logger(name)
