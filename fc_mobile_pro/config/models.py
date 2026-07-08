"""
Configuration models using Pydantic for validation
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any, List
from enum import Enum


class InputMode(str, Enum):
    PC = "pc"
    ANDROID = "android"


class VisionConfig(BaseModel):
    template_match_threshold: float = Field(0.75, ge=0.0, le=1.0)
    ocr_lang: str = "en"
    use_gpu: bool = True
    screen_capture_fps: int = 30
    yolo_model_path: Optional[str] = None
    custom_templates_dir: str = "data/templates"


class GameplayConfig(BaseModel):
    aggression: float = Field(0.75, ge=0.0, le=1.0)
    pass_frequency: float = Field(0.65, ge=0.0, le=1.0)
    shoot_threshold: float = Field(0.75, ge=0.0, le=1.0)
    use_skill_moves: bool = True
    auto_sprint: bool = True
    defensive_pressure: float = Field(0.5, ge=0.0, le=1.0)
    reaction_delay_min: float = 0.1
    reaction_delay_max: float = 0.4
    preferred_foot: str = "right"
    formation: str = "4-3-3"


class TaskConfig(BaseModel):
    enabled_tasks: List[str] = ["match", "daily_quests"]
    match_count: int = 10
    auto_repair: bool = True
    stamina_threshold: int = 10
    stop_on_error: bool = False
    max_retries: int = 3


class LogConfig(BaseModel):
    level: str = "INFO"
    file_output: bool = True
    log_dir: str = "logs"
    rotation: str = "1 day"
    retention: str = "7 days"


class BotConfig(BaseModel):
    input_mode: InputMode = InputMode.PC
    vision: VisionConfig = Field(default_factory=VisionConfig)
    gameplay: GameplayConfig = Field(default_factory=GameplayConfig)
    tasks: TaskConfig = Field(default_factory=TaskConfig)
    logging: LogConfig = Field(default_factory=LogConfig)
    adb_device: Optional[str] = None
    window_title: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "input_mode": "pc",
                "vision": {
                    "template_match_threshold": 0.75,
                    "use_gpu": True
                },
                "gameplay": {
                    "aggression": 0.75,
                    "use_skill_moves": True
                }
            }
        }

    @validator('adb_device')
    def validate_adb_device(cls, v, values):
        if values.get('input_mode') == InputMode.ANDROID and not v:
            raise ValueError("ADB device ID required for Android mode")
        return v
