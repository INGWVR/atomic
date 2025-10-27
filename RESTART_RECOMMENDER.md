# Перезапуск Recommender Service

## 🔴 ВАЖНО: Необходимо перезапустить сервис!

После внесения изменений в код, старый процесс Python продолжает работать. Нужно его остановить и запустить заново.

## 🛑 Способ 1: Остановить и запустить вручную

### 1. Найдите окно PowerShell с запущенным Recommender Service

Должно быть окно с текстом:

```
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8004 (Press CTRL+C to quit)
```

### 2. Нажмите `Ctrl+C` в этом окне

Это остановит сервис.

### 3. Запустите сервис заново:

```powershell
cd C:\Users\RobotComp.ru\source\stores\atomic
python run_recommender_service.py
```

## 🔄 Способ 2: Перезапустить все сервисы

Если не можете найти нужное окно, перезапустите все сервисы:

```powershell
# 1. Остановите все окна с сервисами (Ctrl+C в каждом)

# 2. Запустите заново:
cd C:\Users\RobotComp.ru\source\stores\atomic
.\start_all_services.ps1
```

## ✅ Проверка после перезапуска

После перезапуска выполните:

```powershell
curl http://localhost:8004/health
```

В ответе должно быть:

```json
{
  "status": "healthy",
  "service": "AI Recommendations Service",
  "cache": {
    "cached": false,
    "cache_age_hours": null
  },
  "cache_ttl_hours": 6
}
```

Если видите поле `"cache"` - значит сервис обновлен! ✅

## 🧪 Тест endpoint для отзывов

После перезапуска проверьте:

```powershell
curl -X POST "http://localhost:8004/api/v1/reviews/generate?game_id=035c4d4c-db82-455d-973e-debeb5748437"
```

Должен вернуться JSON с отзывами, а не 404!

---

**После выполнения обновите страницу игры в браузере!**
