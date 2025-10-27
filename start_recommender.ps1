# Скрипт запуска AI Recommendations Service

Write-Host "🤖 Запуск AI Recommendations Service..." -ForegroundColor Cyan
Write-Host "📍 URL: http://localhost:8004" -ForegroundColor Yellow
Write-Host "📚 API Docs: http://localhost:8004/docs" -ForegroundColor Yellow
Write-Host "🔧 Health Check: http://localhost:8004/health" -ForegroundColor Yellow
Write-Host "═══════════════════════════════════════════════════" -ForegroundColor Gray

# Проверка наличия OPENROUTER_API_KEY
if (-not $env:OPENROUTER_API_KEY) {
    Write-Host "⚠️  ВНИМАНИЕ: Не установлена переменная окружения OPENROUTER_API_KEY" -ForegroundColor Red
    Write-Host "Установите её командой:" -ForegroundColor Yellow
    Write-Host '$env:OPENROUTER_API_KEY="your_api_key_here"' -ForegroundColor White
    Write-Host "Или создайте файл .env с содержимым:" -ForegroundColor Yellow
    Write-Host "OPENROUTER_API_KEY=your_api_key_here" -ForegroundColor White
    Write-Host ""
    $continue = Read-Host "Продолжить без API ключа? (y/n)"
    if ($continue -ne "y") {
        exit 1
    }
}

# Запуск сервиса
python run_recommender_service.py

