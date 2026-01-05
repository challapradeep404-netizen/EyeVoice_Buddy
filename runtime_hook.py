"""
Runtime hook for PyInstaller to fix DLL loading paths
This ensures the frozen executable looks in the correct directory for Python DLLs
"""
import sys
import os

# Fix for PyInstaller frozen executable
if getattr(sys, 'frozen', False):
    # Running as compiled executable
    application_path = sys._MEIPASS
    
    # Add the _internal directory to DLL search path
    if hasattr(os, 'add_dll_directory'):
        # Python 3.8+ on Windows
        internal_path = os.path.join(os.path.dirname(sys.executable), '_internal')
        if os.path.exists(internal_path):
            os.add_dll_directory(internal_path)
    
    # Also set PATH environment variable
    internal_path = os.path.join(os.path.dirname(sys.executable), '_internal')
    if os.path.exists(internal_path):
        os.environ['PATH'] = internal_path + os.pathsep + os.environ.get('PATH', '')
