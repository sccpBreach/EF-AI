"""
FC Mobile Bot Package
"""

__version__ = "1.0.0"
__author__ = "FC Mobile Bot Team"

from .core.engine import CoreEngine, BotState
from .config.config_handler import ConfigHandler
from .vision.screen_capture import ScreenCapture
from .vision.template_matcher import TemplateMatcher
from .vision.ocr_handler import OCRHandler
from .controllers.input_controller import InputController
from .tasks.base_task import BaseTask
from .tasks.match_task import MatchTask
from .tasks.daily_tasks import DailyTasks

__all__ = [
    'CoreEngine',
    'BotState',
    'ConfigHandler',
    'ScreenCapture',
    'TemplateMatcher',
    'OCRHandler',
    'InputController',
    'BaseTask',
    'MatchTask',
    'DailyTasks'
]
