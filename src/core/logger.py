import logging
import sys
from pathlib import Path
from datetime import datetime

def setup_logger(name: str = "EyeVoiceBuddy", log_dir: str = "logs", level: int = logging.INFO) -> logging.Logger:
    """
    Sets up a centralized logger with console and file handlers.
    """
    # Create logs directory if it doesn't exist
    log_path = Path(log_dir)
    log_path.mkdir(exist_ok=True)

    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Check if handlers already exist to avoid duplicate logs
    if logger.hasHandlers():
        return logger

    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # File Handler
    current_time = datetime.now().strftime("%Y-%m-%d")
    file_handler = logging.FileHandler(log_path / f"{current_time}.log", encoding='utf-8')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger

# Global instance for easy import
logger = setup_logger()
