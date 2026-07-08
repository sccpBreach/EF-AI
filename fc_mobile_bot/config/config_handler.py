"""
Configuration Handler
Load dan manage configuration dari YAML file
"""

import yaml
from typing import Dict, Any, Optional
import logging
import os

logger = logging.getLogger(__name__)


class ConfigHandler:
    """
    Handler untuk load dan access configuration
    """
    
    DEFAULT_CONFIG = {
        "bot": {
            "name": "FC Mobile Bot",
            "version": "1.0.0",
            "debug_mode": False
        },
        "vision": {
            "template_threshold": 0.8,
            "ocr_language": "eng",
            "screenshot_interval": 0.5
        },
        "controller": {
            "mode": "pc",
            "adb_device": None,
            "click_duration": 0.1
        },
        "tasks": {
            "auto_match": True,
            "match_type": "vs_attack",
            "daily_objectives": True,
            "use_boosters": False
        },
        "logging": {
            "level": "INFO",
            "file": "bot.log"
        }
    }
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path
        self.config = self.DEFAULT_CONFIG.copy()
        
        if config_path and os.path.exists(config_path):
            self.load_config(config_path)
        
        logger.info("ConfigHandler initialized")
    
    def load_config(self, path: str) -> bool:
        """
        Load configuration dari YAML file
        """
        try:
            with open(path, 'r', encoding='utf-8') as f:
                loaded_config = yaml.safe_load(f)
            
            if loaded_config:
                # Merge dengan default config
                self._merge_config(loaded_config)
                logger.info(f"Configuration loaded from: {path}")
                return True
            
            logger.warning(f"Empty config file: {path}")
            return False
            
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            return False
    
    def _merge_config(self, new_config: Dict[str, Any]):
        """Merge new config dengan existing config"""
        for key, value in new_config.items():
            if isinstance(value, dict) and key in self.config:
                self.config[key].update(value)
            else:
                self.config[key] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value dengan dot notation
        Example: get("vision.template_threshold")
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> bool:
        """
        Set configuration value dengan dot notation
        """
        try:
            keys = key.split('.')
            config = self.config
            
            for k in keys[:-1]:
                if k not in config:
                    config[k] = {}
                config = config[k]
            
            config[keys[-1]] = value
            logger.debug(f"Config updated: {key} = {value}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to set config: {e}")
            return False
    
    def save_config(self, path: Optional[str] = None) -> bool:
        """
        Save current configuration to YAML file
        """
        try:
            save_path = path or self.config_path
            if not save_path:
                logger.error("No config path specified")
                return False
            
            with open(save_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False)
            
            logger.info(f"Configuration saved to: {save_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save config: {e}")
            return False
    
    def get_all(self) -> Dict[str, Any]:
        """Get seluruh configuration"""
        return self.config.copy()
    
    def reset_to_default(self):
        """Reset configuration ke default"""
        self.config = self.DEFAULT_CONFIG.copy()
        logger.info("Configuration reset to default")
