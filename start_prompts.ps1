# Скрипт запуска Prompts Manager Service

Write-Host "🤖 Запуск Prompts Manager Service..." -ForegroundColor Cyan
Write-Host "📍 URL: http://localhost:8006" -ForegroundColor Yellow
Write-Host "📋 API Docs: http://localhost:8006/docs" -ForegroundColor Yellow
Write-Host "🏥 Health Check: http://localhost:8006/health" -ForegroundColor Yellow
Write-Host "═══════════════════════════════════════════════════" -ForegroundColor Gray

# Запуск сервиса
python run_prompts_service.py

