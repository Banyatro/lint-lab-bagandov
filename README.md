# Lint Lab: статический анализ и линтеры

![Lint & Static Analysis](https://github.com/<USER>/<REPO>/actions/workflows/lint.yml/badge.svg)

Starter-репозиторий для лабораторной работы по статическому анализу и линтерам.

## Что внутри

- `src/legacy_module.py` — код с намеренными проблемами (стиль, баги, типы, security).
- `tests/` — минимальные тесты, фиксирующие текущее поведение.
- `pyproject.toml` — конфигурация `ruff` и `mypy`.
- `.github/workflows/lint.yml` — CI с линтерами.

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

ruff check .
ruff format --check .
mypy src
bandit -r src -ll
pytest -q
```

## Задание

См. файл `TASKS.md` в репозитории (выдаётся преподавателем) или инструкцию на занятии.

## Бейдж

Замените `<USER>` и `<REPO>` в бейдже на свои.