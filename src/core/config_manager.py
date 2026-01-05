import json
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Any, Dict
from .logger import logger

DEFAULT_CONFIG_PATH = Path("config/settings.json")

@dataclass
class EyeTrackingConfig:
    enabled: bool = True
    camera_index: int = 0
    smooth_factor: float = 0.5
    blink_threshold: float = 0.2
    sensitivity_x: float = 1.0
    sensitivity_y: float = 1.0
    auto_start: bool = False

@dataclass
class VoiceConfig:
    enabled: bool = True
    activation_word: str = "buddy"
    language: str = "en-us"
    volume: float = 1.0
    offline_mode: bool = False
    primary_stt: str = "online" # "online" or "offline"
    stt_model_size: str = "tiny.en"
    local_model_name: str = "orca-mini-3b-v2.q4_0.gguf"
    gemini_api_key: str = ""

@dataclass
class AppConfig:
    eye_tracking: EyeTrackingConfig
    voice: VoiceConfig
    theme: str = "dark"
    always_on_top: bool = False
    user_id: str = ""

class ConfigManager:
    def __init__(self, config_path: Path = DEFAULT_CONFIG_PATH):
        self.config_path = config_path
        self.config = self.load_config()

    def load_config(self) -> AppConfig:
        """Loads configuration from file or creates default."""
        if not self.config_path.exists():
            logger.info("Config file not found. Creating default configuration.")
            default_config = AppConfig(
                eye_tracking=EyeTrackingConfig(),
                voice=VoiceConfig()
            )
            self.save_config(default_config)
            return default_config

        try:
            with open(self.config_path, 'r') as f:
                data = json.load(f)
                # Parse nested dataclasses safely
                eye_tracking = EyeTrackingConfig(**data.get('eye_tracking', {}))
                voice = VoiceConfig(**data.get('voice', {}))
                
                return AppConfig(
                    eye_tracking=eye_tracking,
                    voice=voice,
                    theme=data.get('theme', 'dark'),
                    always_on_top=data.get('always_on_top', False),
                    user_id=data.get('user_id', '')
                )
        except Exception as e:
            logger.error(f"Failed to load config: {e}. Using default.")
            return AppConfig(eye_tracking=EyeTrackingConfig(), voice=VoiceConfig())

    def save_config(self, config: AppConfig = None):
        """Saves current configuration to file."""
        if config:
            self.config = config
        
        try:
            # Ensure directory exists
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.config_path, 'w') as f:
                json.dump(asdict(self.config), f, indent=4)
            logger.info("Configuration saved successfully.")
        except Exception as e:
            logger.error(f"Failed to save config: {e}")

    def update(self, section: str, key: str, value: Any):
        """Updates a specific configuration value."""
        if section == "root":
            if hasattr(self.config, key):
                setattr(self.config, key, value)
        elif hasattr(self.config, section):
            section_obj = getattr(self.config, section)
            if hasattr(section_obj, key):
                setattr(section_obj, key, value)
        
        self.save_config()

# Global config instance
config_manager = ConfigManager()
