$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    throw "Python Launcher (py.exe) was not found. Install Python 3.11 first."
}

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    py -3.11 -m venv .venv
}

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
& $python -m pip install --upgrade pip setuptools wheel
& $python -m pip install -r requirements.txt

Write-Host ""
Write-Host "Core setup complete. For strict studio mode install both premium local stacks:"
Write-Host "  .\.venv\Scripts\python.exe -m pip install -r requirements-expressive.txt"
Write-Host "  .\.venv\Scripts\python.exe -m pip install -r requirements-vision.txt"
Write-Host ""
Write-Host "Then run: .\reel.bat --doctor"
