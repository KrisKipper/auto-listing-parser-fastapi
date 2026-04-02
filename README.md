# Test Task: ENCAR Parser + Landing

Минимальный стек:
- `Python 3.11+`
- `FastAPI`
- `Playwright` (для парсинга ENCAR)
- `APScheduler` (обновление раз в сутки)
- фронт: `HTML/CSS/JS` (адаптивный лендинг)

## Что реализовано

1. Парсинг ENCAR:
   - поля: `brand`, `model`, `year`, `mileage`, `price`, `photo`, `source_url`;
   - сохранение в `data/cars.json`;
   - автoобновление 1 раз в сутки.

2. Landing page:
   - адаптивная сетка карточек;
   - карточка: фото, название, год, пробег, цена, кнопка;
   - ручное обновление через кнопку.

## Запуск локально

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
uvicorn app.main:app --reload
```

Открыть: `http://127.0.0.1:8000`

## API

- `GET /api/cars` — получить текущие данные;
- `POST /api/sync` — запустить обновление вручную;
- `GET /health` — проверка статуса.

## Где настраивать

- URL ENCAR и лимит карточек: `app/config.py`.

## Важно

ENCAR может менять разметку и/или включать антибот-защиту. В проекте заложены универсальные селекторы, но для production обычно добавляют:
- прокси/ротацию;
- ретраи и логирование;
- fallback-парсинг из API/JSON-скриптов страницы.
