Write-Host "--- Launching Threads Bot ---" -ForegroundColor Cyan

# Start Backend
Write-Host "Starting Backend on http://localhost:8000..." -ForegroundColor Yellow
Start-Process cmd -ArgumentList "/c cd backend && set PYTHONPATH=.. && ..\.venv\Scripts\python app/main.py" -WindowStyle Normal

# Start Frontend
Write-Host "Starting Frontend on http://localhost:9999..." -ForegroundColor Yellow
Start-Process cmd -ArgumentList "/c cd frontend && npm run dev" -WindowStyle Normal

Write-Host "System is starting up. Check the new terminal windows for logs." -ForegroundColor Green
