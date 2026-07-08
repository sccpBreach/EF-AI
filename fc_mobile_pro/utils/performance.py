"""
Performance monitoring and metrics collection
"""
import time
import psutil
from typing import Dict, Optional, List
from dataclasses import dataclass, field
from datetime import datetime
from contextlib import contextmanager
from .logger import get_logger

logger = get_logger("performance")


@dataclass
class PerformanceMetrics:
    """Track performance metrics"""
    fps: float = 0.0
    avg_reaction_time: float = 0.0
    memory_usage_mb: float = 0.0
    cpu_usage_percent: float = 0.0
    actions_per_minute: float = 0.0
    success_rate: float = 0.0
    total_actions: int = 0
    successful_actions: int = 0
    errors: int = 0
    uptime_seconds: float = 0.0
    
    def to_dict(self) -> Dict:
        return {
            "fps": self.fps,
            "avg_reaction_time_ms": round(self.avg_reaction_time * 1000, 2),
            "memory_mb": round(self.memory_usage_mb, 2),
            "cpu_percent": round(self.cpu_usage_percent, 2),
            "actions_per_min": round(self.actions_per_minute, 2),
            "success_rate_percent": round(self.success_rate * 100, 2),
            "total_actions": self.total_actions,
            "successful_actions": self.successful_actions,
            "errors": self.errors,
            "uptime_minutes": round(self.uptime_seconds / 60, 2)
        }


class PerformanceMonitor:
    """Monitor bot performance in real-time"""
    
    def __init__(self):
        self.start_time = time.time()
        self.frame_times: List[float] = []
        self.reaction_times: List[float] = []
        self.action_timestamps: List[float] = []
        self.process = psutil.Process()
        self._last_memory = 0.0
        self._last_cpu = 0.0
        
    @contextmanager
    def measure_frame(self):
        """Context manager to measure frame processing time"""
        start = time.perf_counter()
        try:
            yield
        finally:
            frame_time = time.perf_counter() - start
            self.frame_times.append(frame_time)
            # Keep only last 60 frames
            if len(self.frame_times) > 60:
                self.frame_times.pop(0)
    
    @contextmanager
    def measure_reaction(self, action_name: str):
        """Context manager to measure reaction time for an action"""
        start = time.perf_counter()
        success = False
        try:
            yield
            success = True
        finally:
            reaction_time = time.perf_counter() - start
            self.reaction_times.append(reaction_time)
            self.action_timestamps.append(time.time())
            
            if len(self.reaction_times) > 100:
                self.reaction_times.pop(0)
            if len(self.action_timestamps) > 1000:
                self.action_timestamps.pop(0)
            
            logger.debug(f"Action '{action_name}' completed in {reaction_time*1000:.2f}ms", 
                        extra={"performance": True})
    
    def record_action(self, success: bool = True):
        """Record an action execution"""
        self.action_timestamps.append(time.time())
        if success:
            pass  # Track in metrics calculation
        else:
            pass  # Track errors separately
        
        if len(self.action_timestamps) > 1000:
            self.action_timestamps.pop(0)
    
    def get_metrics(self) -> PerformanceMetrics:
        """Get current performance metrics"""
        # Calculate FPS
        if self.frame_times:
            avg_frame_time = sum(self.frame_times) / len(self.frame_times)
            fps = 1.0 / avg_frame_time if avg_frame_time > 0 else 0.0
        else:
            fps = 0.0
        
        # Calculate average reaction time
        avg_reaction = (sum(self.reaction_times) / len(self.reaction_times) 
                       if self.reaction_times else 0.0)
        
        # Calculate actions per minute
        now = time.time()
        recent_actions = [t for t in self.action_timestamps if now - t < 60]
        apm = len(recent_actions)
        
        # System resources
        memory_mb = self.process.memory_info().rss / 1024 / 1024
        cpu_percent = self.process.cpu_percent(interval=0.1)
        
        # Uptime
        uptime = now - self.start_time
        
        return PerformanceMetrics(
            fps=fps,
            avg_reaction_time=avg_reaction,
            memory_usage_mb=memory_mb,
            cpu_usage_percent=cpu_percent,
            actions_per_minute=apm,
            uptime_seconds=uptime
        )
    
    def log_metrics(self, interval_seconds: int = 30):
        """Periodically log performance metrics"""
        metrics = self.get_metrics()
        logger.info(f"Performance: FPS={metrics.fps:.1f}, "
                   f"Reaction={metrics.avg_reaction_time*1000:.1f}ms, "
                   f"APM={metrics.actions_per_minute:.1f}, "
                   f"Memory={metrics.memory_usage_mb:.1f}MB",
                   extra={"performance": True})


# Global monitor instance
_monitor: Optional[PerformanceMonitor] = None

def get_monitor() -> PerformanceMonitor:
    """Get or create performance monitor instance"""
    global _monitor
    if _monitor is None:
        _monitor = PerformanceMonitor()
    return _monitor
