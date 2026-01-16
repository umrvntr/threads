Write-Host "--- Threads Bot Setup ---" -ForegroundColor Cyan

# 1. Backend Setup
if (-Not (Test-Path ".venv")) {
    Write-Host "Setting up Python virtual environment..." -ForegroundColor Yellow
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Failed to create virtual environment. Ensure Python is installed and in your PATH." -ForegroundColor Red
        exit 1
    }
}
else {
    Write-Host "Virtual environment (.venv) already exists. Skipping creation..." -ForegroundColor Green
}

Write-Host "Installing backend dependencies..." -ForegroundColor Yellow
& .venv\Scripts\pip install -r backend/requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to install backend dependencies." -ForegroundColor Red
    exit 1
}

# 2. Frontend Setup
Write-Host "Setting up frontend dependencies..." -ForegroundColor Yellow
Set-Location frontend
npm install
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to install frontend dependencies." -ForegroundColor Red
    exit 1
}
Set-Location ..

Write-Host "--- Setup Complete! ---" -ForegroundColor Green
Write-Host "Run .\start.ps1 to launch the system." -ForegroundColor Cyan
