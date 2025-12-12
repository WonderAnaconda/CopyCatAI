$root = $PSScriptRoot

Write-Host "Starting Style Writer Application..." -ForegroundColor Cyan

# Start Backend
Write-Host "Launching Backend (FastAPI)..." -ForegroundColor Green
Start-Process -FilePath "cmd.exe" -ArgumentList "/k .venv\Scripts\activate.bat && uvicorn backend.main:app --reload --port 8000" -WorkingDirectory $root

# Start Frontend
Write-Host "Launching Frontend (Vite)..." -ForegroundColor Green
Start-Process -FilePath "cmd.exe" -ArgumentList "/k npm run dev" -WorkingDirectory "$root\frontend"

Write-Host "`nServers started in new windows!" -ForegroundColor Cyan
Write-Host "If windows close immediately, check for errors."
Write-Host "Backend: http://localhost:8000/docs"
Write-Host "Frontend: http://localhost:5173"
