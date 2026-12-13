# Kinetix

Веб-сервис для пошагового решения задач математического программирования и теории массового обслуживания (СМО) с точными рациональными вычислениями (`fractions.Fraction`), визуализацией в KaTeX и SVG-графиками.

## Поддерживаемые методы и режимы

Приложение работает в двух режимах:
1. **Вариант из методички** — встроенные задачи с готовыми пошаговыми решениями и формулами.
2. **Свой ввод** — интерактивные редакторы для произвольных входных данных.

Реализованы 4 метода:
- **Метод потенциалов (Транспортная задача)** — метод минимального элемента и северо-западного угла, автобалансировка открытых моделей, устранение вырожденности, пошаговые потенциалы $u_i, v_j$, оценки $\Delta_{ij}$ и цикл пересчёта. Встроен **Вариант №6** ($F^* = 450$) + перекрёстная проверка симплекс-методом.
- **Симплекс-метод** — однофазный и двухфазный симплекс-метод с правилом Бланда, таблицами и выделением разрешающих элементов. Встроены **Вариант №6 (стр. 9)** и эквивалентная постановка ТЗ Варианта №6 ($F^* = 450$).
- **Графический (геометрический) метод** — 2D задачи ЛП с выводом граничных прямых, угловых точек, вектора-градиента, линии уровня и SVG-графика ОДР. Встроен **Вариант №6 (стр. 9)** ($3x_1 + 5x_2 \ge 8,\; -3x_1 + 10x_2 \le 16,\; F \to \min$).
- **Система массового обслуживания (СМО)** — модели Эрланга $M/M/n/0$, $M/M/n/m$ и $M/M/n/\infty$ с выводом всех вероятностей состояний, показателей эффективности и ответов на 6 контрольных вопросов. Встроены **Вариант №1 (АЗС, $\lambda = 3$)**, **Вариант №2 ($\lambda = 5$)** и **Задание 1 ($n = 1$)**.

## Архитектура

```text
app/
├── api/v1/          # FastAPI роутеры (/api/presets, /api/solve/*)
├── core/            # Конфигурация (Pydantic Settings) и исключения
├── domain/
│   ├── formatting.py
│   ├── presets_data.py
│   └── solvers/     # Чистая математическая логика (transportation, simplex, graphical, queueing)
├── schemas/         # Pydantic v2 схемы запросов и ответов
├── services/        # Прикладной слой оркестрации
└── main.py          # Точка входа FastAPI + /health, /ready
frontend/            # Vue 3 + TypeScript + Tailwind CSS + Pinia + KaTeX
tests/               # Модульные и API-тесты (pytest)
```

## Локальный запуск

### Backend

```bash
python -m venv .venv
source .venv/bin/activate  # или .venv\Scripts\Activate.ps1 на Windows
pip install -r requirements.txt -r requirements-dev.txt
uvicorn app.main:app --host 127.0.0.1 --port 51236 --reload
```

### Frontend

```bash
cd frontend
npm ci
npm run dev
```

## Проверки качества (QA)

```bash
ruff check app tests
ruff format --check app tests
mypy app --ignore-missing-imports
python -m pytest -v tests

cd frontend && npx vue-tsc --noEmit && npm run build
```

## Docker и CI/CD

Запуск backend в контейнере:

```bash
docker compose up -d --build
```

В `.github/workflows/deploy.yml` настроен полный пайплайн:
1. `test-backend` (`ruff`, `mypy`, `pytest`)
2. `build-frontend` (`vue-tsc`, `vite build`)
3. `deploy` (деплой на VPS по SSH/SCP в `~/Kinetix`)
4. `notify` (уведомление в Telegram со временем и статусом этапов)

Необходимые GitHub Secrets / Variables: `SERVER_IP`, `SERVER_USER`, `SSH_PRIVATE_KEY`, `SERVER_PORT` (var), `BOT_TOKEN`, `TG_NOTIFY_CHAT_ID`.
