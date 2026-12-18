# Lint Lab: статический анализ и линтеры

![Lint & Static Analysis](https://github.com/Banyatro/lint-lab-bagandov/actions/workflows/lint.yml/badge.svg)

Лабораторная работа по статическому анализу и линтерам.
Выполнил: Багандов. Отчёт — в файле [REPORT.md](REPORT.md).


## Что внутри

- `src/legacy_module.py` — legacy-код после рефакторинга: исправлены проблемы
  стиля, багов, типизации и безопасности, найденные линтерами.
- `tests/` — расширенный набор тестов (13 шт.), включая регресс-тесты на
  исправленные дефекты (мутабельный дефолт, `process(None)`, SHA-256).
- `pyproject.toml` — конфигурация `ruff` (15 семейств правил) и `mypy`
  (strict-режим для пакета `src/`).
- `reports/` — снимки выводов линтеров: `*-baseline.txt` («как было») и
  `*-after.txt` («как стало»).
- `.github/workflows/lint.yml` — CI с линтерами.

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

ruff check .          # 0 проблем
ruff format --check . # всё отформатировано
mypy src              # Success (strict для src)
bandit -r src -ll     # 0 проблем уровня medium+
pytest -q             # 13 passed
```

## Переменные окружения

- `LINT_LAB_ADMIN_PASSWORD` — пароль для `authenticate()` (ранее он был
  захардкожен в коде, что находили bandit B105 и ruff S105).

Пример: `LINT_LAB_ADMIN_PASSWORD=my-secret ruff check . && pytest -q`

