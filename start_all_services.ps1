# Start All Services Script for Atomic Shop
# PowerShell
# Must be run from the atomic directory

Write-Host ""
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "STARTING ALL SERVICES - Atomic Shop" -ForegroundColor Yellow
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

# Get script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Check virtual environment
if (Test-Path "$ScriptDir\.venv\Scripts\Activate.ps1") {
    Write-Host "Activating virtual environment..." -ForegroundColor Green
    & "$ScriptDir\.venv\Scripts\Activate.ps1"
} else {
    Write-Host "WARNING: Virtual environment not found!" -ForegroundColor Red
    Write-Host "Create it with: cd atomic; python -m venv .venv" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "Starting microservices..." -ForegroundColor Green
Write-Host ""

# Start Catalog Service (port 8000)
Write-Host "[1/7] Catalog Service (port 8000)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$ScriptDir'; .\.venv\Scripts\Activate.ps1; python run_catalog_service.py"
Start-Sleep -Seconds 2

# Start Cart Service (port 8001)
Write-Host "[2/7] Cart Service (port 8001)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$ScriptDir'; .\.venv\Scripts\Activate.ps1; python run_cart_service.py"
Start-Sleep -Seconds 2

# Start Orders Service (port 8002)
Write-Host "[3/7] Orders Service (port 8002)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$ScriptDir'; .\.venv\Scripts\Activate.ps1; python run_orders_service.py"
Start-Sleep -Seconds 2

# Start Auth Service (port 8003)
Write-Host "[4/7] Auth Service (port 8003)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$ScriptDir'; .\.venv\Scripts\Activate.ps1; python run_auth_service.py"
Start-Sleep -Seconds 2

# Start Recommender Service (port 8004)
Write-Host "[5/7] AI Recommender Service (port 8004)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$ScriptDir'; .\.venv\Scripts\Activate.ps1; python run_recommender_service.py"
Start-Sleep -Seconds 2

# Start Prompts Manager Service (port 8006)
Write-Host "[6/7] Prompts Manager Service (port 8006)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$ScriptDir'; .\.venv\Scripts\Activate.ps1; python run_prompts_service.py"
Start-Sleep -Seconds 2

# Start Frontend (port 8080)
Write-Host "[7/7] Frontend (port 8080)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$ScriptDir'; .\.venv\Scripts\Activate.ps1; python start_frontend.py"

Write-Host ""
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "All services started successfully!" -ForegroundColor Green
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Available URLs:" -ForegroundColor Yellow
Write-Host "  Catalog API:     http://localhost:8000/docs" -ForegroundColor White
Write-Host "  Cart API:        http://localhost:8001/docs" -ForegroundColor White
Write-Host "  Orders API:      http://localhost:8002/docs" -ForegroundColor White
Write-Host "  Auth API:        http://localhost:8003/docs" -ForegroundColor White
Write-Host "  Recommender API: http://localhost:8004/docs" -ForegroundColor White
Write-Host "  Prompts API:     http://localhost:8006/docs" -ForegroundColor White
Write-Host "  Frontend:        http://localhost:8080" -ForegroundColor White
Write-Host ""
Write-Host "To stop all services, close all PowerShell windows" -ForegroundColor Yellow
Write-Host ""
