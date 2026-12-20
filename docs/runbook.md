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

## Дії при виникненні HTTP 500

### Виявлення інциденту

Перевірити стан сервісу та кількість серверних помилок:

```bash
curl http://127.0.0.1:8000/metrics
```

Перевірити працездатність основного ендпойнта:

```bash
curl -i http://127.0.0.1:8000/items
```

Очікуваний результат:

```text
HTTP/1.1 200 OK
```

### Аналіз логів

Знайти останні п'ять відповідей HTTP 500 у Windows CMD:

```cmd
powershell -Command "Get-Content incident.log -Encoding UTF8 | Select-String 'status.*: 500,' | Select-Object -Last 5"
```

Замість incident.log за потреби вказати поточний файл логів.

Перевірити поля:

- ts — час виникнення помилки.
- request_id — ідентифікатор запиту.
- path — шлях проблемного ендпойнта.
- status — HTTP-статус.
- error — назва винятку.

### Порядок відновлення

1. Зберегти поточні логи та значення метрик.
2. Визначити останню зміну, після якої виникли помилки.
3. Тимчасово відключити проблемний модуль або виконати відкат.
4. Перезапустити сервіс.
5. Перевірити доступність /health та /items.
6. Повторити навантажувальне тестування.
7. Переконатися, що кількість серверних помилок не збільшується.

### Перевірка після відновлення

```bash
python tools/healthcheck.py http://127.0.0.1:8000
```

```bash
python tools/load.py --seconds 120
```

```bash
curl http://127.0.0.1:8000/metrics
```

Очікуваний результат для щойно перезапущеного сервісу:

- Healthcheck повертає код завершення 0.
- GET /items повертає HTTP 200.
- errors_total дорівнює 0.
- У звіті навантаження відсутні відповіді HTTP 500.

Успішна відповідь /health не гарантує працездатність
усіх ендпойнтів, тому необхідно додатково перевіряти
основні операції сервісу.

### Пов'язані документи

- [Постмортем інциденту 20.12.2026](postmortems/2026-12-20-archive-window.md)
- [Процедура відкату](rollback.md)
- [SLO та Error Budget](slo.md)