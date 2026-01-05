import sys
import os
from pathlib import Path

# Fix DLL loading for PyInstaller frozen executable
if getattr(sys, 'frozen', False):
    # Running as compiled executable
    exe_dir = os.path.dirname(sys.executable)
    internal_dir = os.path.join(exe_dir, '_internal')
    
    # Add _internal directory to DLL search path (Python 3.8+)
    if hasattr(os, 'add_dll_directory') and os.path.exists(internal_dir):
        os.add_dll_directory(internal_dir)
    
    # Also update PATH environment variable
    if os.path.exists(internal_dir):
        os.environ['PATH'] = internal_dir + os.pathsep + os.environ.get('PATH', '')

# Add project root to sys.path to allow absolute imports from 'src'
project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

import threading
from PySide6.QtWidgets import QApplication
from src.core.logger import logger
from src.core.config_manager import config_manager
from src.ui.main_window import MainWindow
from src.ui.tray_icon import SystemTray
from src.voice.stt_engine import stt_engine
from src.voice.command_processor import command_processor # Initialize

def main():
    logger.info("Starting EyeVoice Buddy...")
    
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False) # Keep running for tray

    # Create Main Window
    window = MainWindow()
    
    # Create Tray Icon
    tray = SystemTray()
    
    # Start Voice Assistant (if enabled)
    if config_manager.config.voice.enabled:
        stt_engine.start()

    window.show()
    
    exit_code = app.exec()
    
    # Cleanup
    stt_engine.stop()
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
