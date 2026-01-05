# Cleanup script for GitHub preparation
# Removes test files, debug scripts, and temporary files

Write-Host "=== EyeVoice Buddy - GitHub Cleanup ===" -ForegroundColor Cyan
Write-Host ""

$filesToRemove = @(
    # Test files
    "test_all_models.py",
    "test_app_tts.py",
    "test_files.py",
    "test_final_offline.py",
    "test_gemini_new.py",
    "test_local_llm.py",
    "test_tts.py",
    "test_vision.py",
    "test_voice_components.py",
    "test_whisper.py",
    "test_yt_automation.py",
    "test_yt_regex.py",
    
    # Debug/utility scripts
    "check_mp.py",
    "check_volume.py",
    "debug_mp.py",
    "debug_paths.py",
    "diagnose_audio.py",
    "convert_to_word.py",
    "list_gemini_models.py",
    
    # Log files
    "audio_log.txt",
    "test_results.txt",
    "gemini_models_list.txt",
    
    # Sensitive files
    "apikey.txt",
    
    # Old spec file
    "eyevoice_buddy.spec",
    
    # Build artifacts (large files)
    "EyeVoiceBuddy_Portable_20260105_104322.zip",
    "EyeVoiceBuddy_Portable_20260105_112953.zip",
    "EyeVoice_Buddy_Technical_Documentation.docx",
    
    # Old cleanup script
    "cleanup_dev_files.ps1"
)

$removedCount = 0
$notFoundCount = 0

Write-Host "Removing unnecessary files..." -ForegroundColor Yellow
Write-Host ""

foreach ($file in $filesToRemove) {
    if (Test-Path $file) {
        Remove-Item $file -Force
        Write-Host "  ✓ Removed: $file" -ForegroundColor Green
        $removedCount++
    } else {
        Write-Host "  - Not found: $file" -ForegroundColor Gray
        $notFoundCount++
    }
}

Write-Host ""
Write-Host "=== Cleanup Summary ===" -ForegroundColor Cyan
Write-Host "  Files removed: $removedCount" -ForegroundColor Green
Write-Host "  Files not found: $notFoundCount" -ForegroundColor Gray
Write-Host ""

# Clean up __pycache__ directories
Write-Host "Removing __pycache__ directories..." -ForegroundColor Yellow
Get-ChildItem -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force
Write-Host "  ✓ Removed all __pycache__ directories" -ForegroundColor Green
Write-Host ""

# Clean up .pyc files
Write-Host "Removing .pyc files..." -ForegroundColor Yellow
Get-ChildItem -Recurse -Filter "*.pyc" | Remove-Item -Force
Write-Host "  ✓ Removed all .pyc files" -ForegroundColor Green
Write-Host ""

Write-Host "=== Cleanup Complete! ===" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1. Review the new README.md" -ForegroundColor Gray
Write-Host "  2. Add screenshots to assets/ folder" -ForegroundColor Gray
Write-Host "  3. Test the application still works" -ForegroundColor Gray
Write-Host "  4. Commit to Git: git add . && git commit -m 'Prepare for GitHub'" -ForegroundColor Gray
Write-Host ""
