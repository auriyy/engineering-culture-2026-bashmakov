# Runbook

## Як запустити

### Локальний запуск у Windows CMD

```cmd
.venv\Scripts\activate
set APP_ENV=local
python -m app
```

### Локальний запуск у Linux або WSL

```bash
APP_ENV=local make run
```

Очікуваний результат:

```text
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### Запуск опублікованого Docker-образу

Виконайте замість локального запуску:

```bash
docker run -d --name helpdesk -p 8000:8000 -e APP_ENV=production ghcr.io/auriyy/engineering-culture-2026-bashmakov:v0.1.1
```

Перевірити запущений контейнер:

```bash
docker ps --filter name=helpdesk
```

Очікуваний стан контейнера: `Up`.

Перезапустити контейнер:

```bash
docker restart helpdesk
```

## Як перевірити, що сервіс живий

Перевірити доступність сервісу:

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.1"}
```

Перевірити HTTP-статус:

```bash
curl -i http://127.0.0.1:8000/health
```

Очікуваний статус:

```text
HTTP/1.1 200 OK
```

Перевірити доступність списку звернень:

```bash
curl http://127.0.0.1:8000/items
```

Очікувана відповідь для порожнього сховища:

```json
[]
```

### Перевірка метрик

Для локально запущеної поточної версії сервісу:

```bash
curl http://127.0.0.1:8000/metrics
```

Ендпойнт повертає загальну кількість запитів, кількість серверних
помилок, розподіл HTTP-статусів та p95 тривалості запитів
у мілісекундах.

Метрики зберігаються в оперативній пам'яті процесу
та обнуляються після перезапуску сервісу.

## Де логи

Локальний запуск — термінал, у якому запущено сервіс.

Переглянути логи Docker-контейнера:

```bash
docker logs helpdesk
```

Переглянути останні 50 рядків:

```bash
docker logs --tail 50 helpdesk
```

Переглянути логи в реальному часі:

```bash
docker logs -f helpdesk
```

Перевірити стан контейнера:

```bash
docker inspect --format="{{.State.Status}}" helpdesk
```

Очікуваний результат:

```text
running
```

Ознака відсутньої змінної APP_ENV:

```text
RuntimeError: Змінна оточення APP_ENV не задана.
ERROR:    Application startup failed. Exiting.
```

### Структуровані логи

Застосунок записує події у форматі JSON у стандартний потік виведення.

Для збереження логів у файл у Windows CMD:

```cmd
set APP_ENV=local
set PYTHONIOENCODING=utf-8
python -u -m app > service.log 2>&1
```

Перегляд останніх 30 рядків:

```cmd
powershell -Command "Get-Content service.log -Encoding UTF8 -Tail 30"
```

Кожен HTTP-запит містить часову позначку UTC, request_id,
метод, шлях, статус відповіді та тривалість обробки.

## Як відкотити реліз

Зупинити поточний контейнер:

```bash
docker stop helpdesk
```

Запустити попередню робочу версію:

```bash
docker run --rm -p 8000:8000 ghcr.io/auriyy/engineering-culture-2026-bashmakov:v0.1.0
```

Перевірити в іншому терміналі:

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.0"}
```

Детальна процедура та результати відкату:
[Відкат релізу 0.1.1 на 0.1.0](rollback.md).

