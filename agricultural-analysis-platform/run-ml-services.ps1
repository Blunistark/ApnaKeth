# PowerShell script to run all ML services locally
# Run this from the project root: .\run-ml-services.ps1

Write-Host "Starting ML Services..." -ForegroundColor Green

# Start ML VI Service (port 8002)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\ml-vi-service'; ..\venv\Scripts\Activate.ps1; uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload" -WindowStyle Normal

Start-Sleep -Seconds 2

# Start HVSI-ENVI Service (port 8003)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\hvsi-envi-service'; ..\venv\Scripts\Activate.ps1; uvicorn app.main:app --host 0.0.0.0 --port 8003 --reload" -WindowStyle Normal

Start-Sleep -Seconds 2

# Start Weather-Soil Service (port 8004)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\weather-soil-service'; ..\venv\Scripts\Activate.ps1; uvicorn app.main:app --host 0.0.0.0 --port 8004 --reload" -WindowStyle Normal

Write-Host "`nAll ML services started!" -ForegroundColor Green
Write-Host "ML VI Service: http://localhost:8002" -ForegroundColor Cyan
Write-Host "HVSI-ENVI Service: http://localhost:8003" -ForegroundColor Cyan
Write-Host "Weather-Soil Service: http://localhost:8004" -ForegroundColor Cyan
Write-Host "`nPress Ctrl+C in each window to stop services" -ForegroundColor Yellow
