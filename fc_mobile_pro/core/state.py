"""
State management untuk bot FC Mobile.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, Optional
import time

class GameState(Enum):
    """Status permainan."""
    MENU = "menu"
    LOADING = "loading"
    MATCH = "match"
    HALFTIME = "halftime"
    FULLTIME = "fulltime"
    EVENT = "event"

@dataclass
class State:
    """State saat ini dari bot."""
    game_state: GameState = GameState.MENU
    in_possession: bool = False
    score_me: int = 0
    score_opponent: int = 0
    minute: int = 0
    stamina: float = 100.0
    last_action: str = ""
    last_action_time: float = field(default_factory=time.time)
