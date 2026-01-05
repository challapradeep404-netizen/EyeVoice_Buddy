# EyeVoice Buddy - Building Standalone Executable

## Prerequisites
1. **Ensure all models are downloaded**:
   - Run the app at least once: `python src/main.py`
   - This downloads Whisper and GPT4All models to `models/` folder

2. **Install PyInstaller** (done automatically by build script):
   ```powershell
   pip install pyinstaller
   ```

## Build Process

### Option 1: Automated Build (Recommended)
```powershell
# Run the build script
.\build_exe.ps1
```

This script will:
1. Install PyInstaller
2. Clean previous builds
3. Verify models exist
4. Build the executable
5. Create a distributable ZIP file

### Option 2: Manual Build
```powershell
# Clean old builds
Remove-Item -Recurse -Force build, dist

# Build
pyinstaller EyeVoiceBuddy.spec --clean --noconfirm
```

## Cleanup Development Files (Optional)
To reduce project size before building:
```powershell
.\cleanup_dev_files.ps1
```

**Warning**: This removes `.git`, `.venv`, and other development files. Only run if you have backups!

## Output
- **Executable**: `dist/EyeVoiceBuddy/EyeVoiceBuddy.exe`
- **Distribution ZIP**: `EyeVoiceBuddy_Portable_<timestamp>.zip`

## Distribution Package Contents
```
EyeVoiceBuddy/
├── EyeVoiceBuddy.exe       # Main executable
├── models/                  # AI models (Whisper, GPT4All)
├── config/                  # Configuration templates
├── assets/                  # Resources
├── docs/                    # Documentation
├── README.txt               # User guide
└── [DLL files]              # Dependencies
```

## Package Size
- **Typical size**: 800 MB - 1.2 GB (includes AI models)
- **Compressed ZIP**: ~400-600 MB

## Testing the Executable
1. Navigate to `dist/EyeVoiceBuddy/`
2. Run `EyeVoiceBuddy.exe`
3. Test all features:
   - Eye tracking
   - Voice commands
   - Gestures
   - File operations

## Distributing to Other Computers

### For Users:
1. Share the ZIP file: `EyeVoiceBuddy_Portable_<timestamp>.zip`
2. Users extract to any folder
3. Run `EyeVoiceBuddy.exe`
4. No Python installation required!

### System Requirements:
- Windows 10/11 (64-bit)
- Webcam (for eye tracking)
- Microphone (for voice commands)
- 2 GB free disk space
- Internet connection (for online features)

## Troubleshooting

### "Missing DLL" errors
- Ensure you built on Windows 10/11
- Install Visual C++ Redistributable

### "Model not found" errors
- Verify `models/` folder exists in the same directory as the .exe
- Re-run the build script

### Large file size
- This is normal due to bundled AI models
- Whisper model: ~150 MB
- GPT4All model: ~700 MB
- Python runtime + libraries: ~200 MB

## Advanced: Customizing the Build

Edit `EyeVoiceBuddy.spec` to:
- Change icon: `icon='path/to/icon.ico'`
- Add/remove data files
- Modify hidden imports
- Enable/disable console window

## Notes
- First run may be slower (initializing models)
- Config files are created in the executable's directory
- Logs are saved to `logs/` folder
