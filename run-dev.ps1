<#
PowerShell helper script for Windows development environment setup.

Usage (run from repo root in PowerShell):
    .\run-dev.ps1 -CreateVenv -InstallDeps -Run

Flags:
  -CreateVenv   Create and activate a virtual environment at `./venv` (if not already present)
  -InstallDeps  Install packages from requirements.txt into the venv
  -Run          Start the assistant (python main.py) after setup

Note: This script is intended for manual use in a developer workstation. It avoids destructive actions and does not upload keys or secrets.
#>

param (
    [switch]$CreateVenv = $true,
    [switch]$InstallDeps = $true,
    [switch]$Run = $false
)

function Write-Info($msg) { Write-Host "[INFO]    $msg" -ForegroundColor Cyan }
function Write-Warn($msg) { Write-Host "[WARNING] $msg" -ForegroundColor Yellow }
function Write-Err($msg)  { Write-Host "[ERROR]   $msg" -ForegroundColor Red }

Set-Location -Path (Split-Path -Path $MyInvocation.MyCommand.Definition -Parent)

if ($CreateVenv) {
    if (-Not (Test-Path -Path venv)) {
        Write-Info "Creating virtual environment at .\venv..."
        python -m venv venv
        if ($LASTEXITCODE -ne 0) { Write-Err "Could not create venv. Ensure python is installed and in PATH."; exit 1 }
    }
    else { Write-Info "Virtual environment already exists at .\venv" }

    Write-Info "Activating virtual environment..."
    # Use the activation script for the current session (PowerShell)
    . .\venv\Scripts\Activate.ps1
}

if ($InstallDeps) {
    if (-Not (Test-Path requirements.txt)) { Write-Warn "requirements.txt not found — skipping dependency install." }
    else {
        Write-Info "Installing dependencies from requirements.txt..."
        pip install --upgrade pip
        pip install -r requirements.txt
        if ($LASTEXITCODE -ne 0) { Write-Err "Failed to install dependencies."; exit 2 }
    }
}

if ($Run) {
    Write-Info "Starting the assistant (main.py) — press Ctrl+C to stop."
    python main.py
}

Write-Info "Done. To run the assistant later, activate the venv with:` .\venv\Scripts\Activate.ps1` and then run `python main.py`"
