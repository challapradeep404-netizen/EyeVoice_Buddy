# -*- mode: python ; coding: utf-8 -*-
import os
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Get Python DLL path
python_dll = None
if sys.platform == 'win32':
    python_version = f"python{sys.version_info.major}{sys.version_info.minor}.dll"
    # Check common locations
    possible_paths = [
        os.path.join(sys.prefix, python_version),
        os.path.join(sys.base_prefix, python_version),
        os.path.join(os.path.dirname(sys.executable), python_version),
    ]
    for path in possible_paths:
        if os.path.exists(path):
            python_dll = path
            break

# Collect all hidden imports
hiddenimports = [
    'mediapipe',
    'mediapipe.python',
    'mediapipe.python.solutions',
    'faster_whisper',
    'gpt4all',
    'google.generativeai',
    'firebase_admin',
    'pycaw',
    'pycaw.pycaw',
    'google.auth',
    'google.auth.transport',
    'google.oauth2',
    'googleapiclient',
    'googleapiclient.discovery',
    'googleapiclient.http',
    'google_auth_oauthlib',
    'google_auth_httplib2',
    'sklearn',
    'sklearn.svm',
    'joblib',
    'PIL',
    'PIL.Image',
    'pyautogui',
    'cv2',
    'numpy',
    'PySide6',
    'PySide6.QtCore',
    'PySide6.QtWidgets',
    'PySide6.QtGui',
    'speech_recognition',
    'pyttsx3',
    'comtypes',
    'ctypes',
]

# Collect data files
datas = []

# Add models directory
datas += [('models', 'models')]

# Add config directory (template)
datas += [('config', 'config')]

# Add assets directory
datas += [('assets', 'assets')]

# Add docs directory
datas += [('docs', 'docs')]

# Collect MediaPipe data files
datas += collect_data_files('mediapipe')

# Collect faster-whisper data
datas += collect_data_files('faster_whisper')

# Prepare binaries list
binaries = []
if python_dll:
    binaries.append((python_dll, '.'))

a = Analysis(
    ['src/main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=['runtime_hook.py'],
    excludes=[
        'matplotlib',
        'pandas',
        'scipy',
        'pytest',
        'IPython',
        'PyQt5',
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.QtWidgets',
        'PyQt6',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='EyeVoiceBuddy',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,  # Enable console for debugging
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico' if os.path.exists('assets/icon.ico') else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='EyeVoiceBuddy',
)
