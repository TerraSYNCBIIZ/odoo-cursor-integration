# ============================================================================
# Odoo-Cursor Integration Bundle Script
# ============================================================================
# Run this script to create a .zip file for distribution to team members.
#
# Usage:
#   .\BUNDLE.ps1
#   .\BUNDLE.ps1 -OutputPath "C:\path\to\output.zip"
# ============================================================================

param(
    [string]$OutputPath = "odoo-cursor-integration.zip"
)

$ErrorActionPreference = "Stop"

# Get the directory where this script is located
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host "  Odoo-Cursor Integration Bundle Creator" -ForegroundColor Cyan
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host ""

# Check if we're in the right directory
if (-not (Test-Path "$ScriptDir\.env.template")) {
    Write-Host "ERROR: .env.template not found. Run this from the distribution folder." -ForegroundColor Red
    exit 1
}

# Create the zip file
Write-Host "Creating bundle: $OutputPath" -ForegroundColor Yellow

# Remove existing zip if present
if (Test-Path $OutputPath) {
    Remove-Item $OutputPath -Force
    Write-Host "  - Removed existing zip file" -ForegroundColor DarkGray
}

# Get items to zip (exclude this script and any existing zips)
$ItemsToInclude = @(
    "$ScriptDir\.cursor",
    "$ScriptDir\tools-and-utilities",
    "$ScriptDir\.env.template",
    "$ScriptDir\README.md"
)

# Verify all items exist
foreach ($item in $ItemsToInclude) {
    if (Test-Path $item) {
        Write-Host "  - Including: $(Split-Path -Leaf $item)" -ForegroundColor Green
    } else {
        Write-Host "  - MISSING: $item" -ForegroundColor Red
    }
}

# Create a temp directory for clean packaging
$TempDir = Join-Path $env:TEMP "odoo-cursor-bundle-$(Get-Date -Format 'yyyyMMddHHmmss')"
$PackageDir = Join-Path $TempDir "odoo-cursor-integration"
New-Item -ItemType Directory -Path $PackageDir -Force | Out-Null

# Copy files
foreach ($item in $ItemsToInclude) {
    if (Test-Path $item) {
        $DestPath = Join-Path $PackageDir (Split-Path -Leaf $item)
        if ((Get-Item $item).PSIsContainer) {
            Copy-Item -Path $item -Destination $DestPath -Recurse -Force
        } else {
            Copy-Item -Path $item -Destination $DestPath -Force
        }
    }
}

# Create the zip
$ZipPath = Join-Path (Get-Location) $OutputPath
Compress-Archive -Path "$PackageDir\*" -DestinationPath $ZipPath -Force

# Cleanup
Remove-Item $TempDir -Recurse -Force

Write-Host ""
Write-Host "=" * 60 -ForegroundColor Green
Write-Host "  Bundle created successfully!" -ForegroundColor Green
Write-Host "=" * 60 -ForegroundColor Green
Write-Host ""
Write-Host "Output: $ZipPath" -ForegroundColor Cyan
Write-Host "Size: $([math]::Round((Get-Item $ZipPath).Length / 1KB, 2)) KB" -ForegroundColor Cyan
Write-Host ""
Write-Host "Share this zip with team members. They should:" -ForegroundColor Yellow
Write-Host "  1. Extract to their project folder" -ForegroundColor White
Write-Host "  2. Copy .env.template to .env and fill in credentials" -ForegroundColor White
Write-Host "  3. Run: pip install python-dotenv" -ForegroundColor White
Write-Host "  4. Test: python tools-and-utilities/odoo_client.py" -ForegroundColor White
Write-Host ""

