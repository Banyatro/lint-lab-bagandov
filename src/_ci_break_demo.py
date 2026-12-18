"""ВРЕМЕННЫЙ ФАЙЛ для демонстрации «красного» CI (шаг 6 лабораторной).

Содержит неиспользуемый импорт (F401) и строку длиннее лимита 88
символов (E501) — ruff не пропустит такой код, пайплайн упадёт.
Удаляется следующим коммитом.
"""

import string  # неиспользуемый импорт — F401

TOO_LONG_LINE = "This line is intentionally much longer than the eighty-eight character limit set in the ruff configuration for the lab."
