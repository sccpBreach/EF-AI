"""
Tasks module initialization
Automated tasks untuk FC Mobile
"""

from .base_task import BaseTask
from .daily_tasks import DailyTasks
from .match_task import MatchTask
from .in_game_controller import InGameController, GameSituation, PlayerPosition

__version__ = "1.0.0"

__all__ = [
    "BaseTask",
    "DailyTasks",
    "MatchTask",
    "InGameController",
    "GameSituation",
    "PlayerPosition",
]
