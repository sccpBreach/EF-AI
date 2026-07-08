"""
Configuration loader and manager
"""
import yaml
from pathlib import Path
from typing import Optional, Dict, Any
from .models import BotConfig


class ConfigManager:
    """Manages bot configuration loading and saving"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = Path(config_path) if config_path else Path("config/bot_config.yaml")
        self.config: Optional[BotConfig] = None
        
    def load(self) -> BotConfig:
        """Load configuration from YAML file"""
        if not self.config_path.exists():
            return self.create_default()
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        self.config = BotConfig(**data)
        return self.config
    
    def save(self, config: Optional[BotConfig] = None) -> None:
        """Save configuration to YAML file"""
        cfg = config or self.config
        if not cfg:
            raise ValueError("No configuration to save")
        
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w', encoding='utf-8') as f:
            yaml.dump(cfg.dict(), f, default_flow_style=False, sort_keys=False)
    
    def create_default(self) -> BotConfig:
        """Create default configuration"""
        self.config = BotConfig()
        self.save()
        return self.config
    
    def update(self, **kwargs) -> BotConfig:
        """Update configuration with new values"""
        if not self.config:
            self.load()
        
        # Update nested configs
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
        
        self.save()
        return self.config
