# Build Script for EyeVoice Buddy Standalone Executable
# Run this script to create a distributable .exe package

Write-Host "=== EyeVoice Buddy - Standalone Build Script ===" -ForegroundColor Cyan
Write-Host ""

# Step 0: Check virtual environment
Write-Host "[0/6] Checking Python environment..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
Write-Host "  Using: $pythonVersion" -ForegroundColor Gray

if ($pythonVersion -notmatch "3\.11") {
    Write-Host "  WARNING: Expected Python 3.11.x but found $pythonVersion" -ForegroundColor Red
    Write-Host "  Please activate the virtual environment first:" -ForegroundColor Yellow
    Write-Host "    .venv\Scripts\Activate.ps1" -ForegroundColor Cyan
    Write-Host ""
    $continue = Read-Host "Continue anyway? (y/N)"
    if ($continue -ne "y" -and $continue -ne "Y") {
        exit 1
    }
}

# Step 1: Install PyInstaller
Write-Host "[1/6] Installing PyInstaller..." -ForegroundColor Yellow
pip install pyinstaller

# Step 2: Clean previous builds
Write-Host "[2/6] Cleaning previous builds..." -ForegroundColor Yellow
if (Test-Path "build") { Remove-Item -Recurse -Force "build" }
if (Test-Path "dist") { Remove-Item -Recurse -Force "dist" }
if (Test-Path "__pycache__") { Remove-Item -Recurse -Force "__pycache__" }
Get-ChildItem -Recurse -Filter "*.pyc" | Remove-Item -Force
Get-ChildItem -Recurse -Filter "__pycache__" | Remove-Item -Recurse -Force

# Step 3: Verify models exist
Write-Host "[3/6] Verifying AI models..." -ForegroundColor Yellow
$modelsExist = $true
if (-not (Test-Path "models\whisper")) {
    Write-Host "  WARNING: Whisper models not found in models/whisper/" -ForegroundColor Red
    Write-Host "  Please run the app once to download models before building." -ForegroundColor Red
    $modelsExist = $false
}
if (-not (Test-Path "models\gpt4all")) {
    Write-Host "  WARNING: GPT4All models not found in models/gpt4all/" -ForegroundColor Red
    Write-Host "  Please run the app once to download models before building." -ForegroundColor Red
    $modelsExist = $false
}

if (-not $modelsExist) {
    Write-Host ""
    Write-Host "Build cannot continue without models. Exiting..." -ForegroundColor Red
    exit 1
}

# Step 4: Build with PyInstaller
Write-Host "[4/6] Building executable with PyInstaller..." -ForegroundColor Yellow
Write-Host "  This may take 5-10 minutes..." -ForegroundColor Gray
pyinstaller EyeVoiceBuddy.spec --clean --noconfirm

# Step 5: Verify build
Write-Host "[5/6] Verifying build..." -ForegroundColor Yellow
if (Test-Path "dist\EyeVoiceBuddy\EyeVoiceBuddy.exe") {
    Write-Host "  SUCCESS: Executable created successfully!" -ForegroundColor Green
    
    # Get size
    $size = (Get-ChildItem -Recurse "dist\EyeVoiceBuddy" | Measure-Object -Property Length -Sum).Sum / 1MB
    Write-Host "  Package size: $([math]::Round($size, 2)) MB" -ForegroundColor Gray
} else {
    Write-Host "  ERROR: Build failed! Executable not found." -ForegroundColor Red
    exit 1
}

# Step 6: Create distribution package
Write-Host "[6/6] Creating distribution package..." -ForegroundColor Yellow
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$zipName = "EyeVoiceBuddy_Portable_$timestamp.zip"

# Create README for distribution
$readmeLines = @(
    "# EyeVoice Buddy - Portable Edition",
    "",
    "## Quick Start",
    "1. Extract this ZIP file to any folder",
    "2. Run EyeVoiceBuddy.exe",
    "3. Grant camera/microphone permissions when prompted",
    "",
    "## First-Time Setup",
    "- The app will create a config folder on first run",
    "- For Google Workspace features, add credentials.json to the config folder",
    "- For Firebase features, add firebase_config.json to the config folder",
    "",
    "## System Requirements",
    "- Windows 10/11 (64-bit)",
    "- Webcam (for eye tracking)",
    "- Microphone (for voice commands)",
    "- Internet connection (for online features)",
    "",
    "## Included AI Models",
    "- Whisper STT (Speech-to-Text)",
    "- GPT4All Local LLM",
    "",
    "## Support",
    "For issues or questions, refer to docs/voice_commands.md for command reference.",
    "",
    "Built on: $(Get-Date -Format 'yyyy-MM-dd HH:mm')"
)

$readmeContent = $readmeLines -join "`r`n"
Set-Content -Path "dist\EyeVoiceBuddy\README.txt" -Value $readmeContent

# Compress
Compress-Archive -Path "dist\EyeVoiceBuddy\*" -DestinationPath $zipName -Force

Write-Host ""
Write-Host "=== Build Complete! ===" -ForegroundColor Green
Write-Host "  Executable: dist\EyeVoiceBuddy\EyeVoiceBuddy.exe" -ForegroundColor Cyan
Write-Host "  Distribution: $zipName" -ForegroundColor Cyan
Write-Host ""
Write-Host "To distribute:" -ForegroundColor Yellow
Write-Host "  1. Share the ZIP file: $zipName" -ForegroundColor Gray
Write-Host "  2. Users extract and run EyeVoiceBuddy.exe" -ForegroundColor Gray
Write-Host "  3. No Python installation required!" -ForegroundColor Gray
Write-Host ""
