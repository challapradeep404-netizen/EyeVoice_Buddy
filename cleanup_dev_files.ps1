# Cleanup Script - Remove Unnecessary Development Files
# Run this BEFORE building the executable to reduce package size

Write-Host "=== Cleaning Development Files ===" -ForegroundColor Cyan
Write-Host ""

$itemsToRemove = @(
    ".git",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    ".gitignore",
    ".env",
    "build",
    "dist",
    "*.egg-info"
)

$totalSize = 0

foreach ($item in $itemsToRemove) {
    if (Test-Path $item) {
        $size = (Get-ChildItem -Recurse $item -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum / 1MB
        $totalSize += $size
        
        Write-Host "Removing: $item ($([math]::Round($size, 2)) MB)" -ForegroundColor Yellow
        Remove-Item -Recurse -Force $item -ErrorAction SilentlyContinue
    }
}

# Remove all .pyc files
Write-Host "Removing compiled Python files..." -ForegroundColor Yellow
Get-ChildItem -Recurse -Filter "*.pyc" | Remove-Item -Force -ErrorAction SilentlyContinue

# Remove all __pycache__ directories
Get-ChildItem -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

Write-Host ""
Write-Host "Cleanup complete! Freed ~$([math]::Round($totalSize, 2)) MB" -ForegroundColor Green
Write-Host ""
Write-Host "Note: This removed development files. To restore:" -ForegroundColor Yellow
Write-Host "  - Git repo: git clone <url>" -ForegroundColor Gray
Write-Host "  - Virtual env: python -m venv .venv" -ForegroundColor Gray
Write-Host ""
