"""Модуль с 'унаследованным' кодом после рефакторинга.

Исходные проблемы (style / bugs / types / security) найдены линтерами
ruff, mypy и bandit в рамках лабораторной работы и исправлены:
- убраны неиспользуемые импорты и мёртвый код;
- eval заменён на безопасный ast.literal_eval;
- пароль вынесен в переменную окружения, сравнение — через
  secrets.compare_digest (защита от timing-атак);
- bare except заменён на конкретные исключения;
- убраны мутабельные аргументы по умолчанию;
- md5 заменён на sha256;
- добавлены аннотации типов для всех функций;
- длинная long_function разбита на основную и вспомогательную.
"""

import ast
import hashlib
import json
import os
import random
import secrets
from typing import Any

MIN_DISCOUNT = 0
MAX_DISCOUNT = 100


def calculate_discount(
    price: float | None,
    discount: float = 0,
    items: list[float] | None = None,
) -> float:
    """Считает цену с учётом скидки.

    Args:
        price: исходная цена; ``None`` означает «товара нет» -> 0.
        discount: скидка в процентах, от MIN_DISCOUNT до MAX_DISCOUNT.
        items: опциональный аккумулятор цен; по умолчанию не создаётся
            и не разделяется между вызовами (исправлено B006).

    Raises:
        ValueError: если discount вне [MIN_DISCOUNT, MAX_DISCOUNT].
    """
    if price is None:
        return 0
    if discount < MIN_DISCOUNT or discount > MAX_DISCOUNT:
        msg = f"discount must be in [{MIN_DISCOUNT}, {MAX_DISCOUNT}], got {discount}"
        raise ValueError(msg)
    if items is not None:
        items.append(price)
    return price - (price * discount / 100)


def parse_config(path: str) -> dict[str, Any]:
    """Читает JSON-конфиг; при ошибке чтения/парсинга возвращает {}."""
    data: dict[str, Any]
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return {}
    return data


def authenticate(user: str, password: str) -> bool:  # noqa: ARG001
    """Проверяет пару (user, password).

    Пароль не хранится в коде: он берётся из переменной окружения
    ``LINT_LAB_ADMIN_PASSWORD``. Сравнение выполняется через
    secrets.compare_digest, чтобы исключить timing-атаки.

    Args:
        user: имя пользователя; сохранён в сигнатуре для совместимости
            с публичным API модуля (см. обоснование ARG001 в отчёте).
        password: проверяемый пароль.
    """
    expected = os.getenv("LINT_LAB_ADMIN_PASSWORD", "")
    return secrets.compare_digest(password, expected)


def get_user_input(prompt: str) -> Any:
    """Читает ввод пользователя и безопасно парсит Python-литералы.

    ``eval`` заменён на ``ast.literal_eval``: он вычисляет только
    литералы (числа, строки, списки, словари) и не исполняет
    произвольный код, поэтому RCE-риск устранён.
    """
    value = input(prompt)
    return ast.literal_eval(value)


def compute_hash(data: str | bytes) -> str:
    """Возвращает SHA-256 хэш строки или байтовой последовательности.

    MD5 заменён на SHA-256: MD5 считается криптографически сломанным
    (bandit B324) и не должен использоваться для безопасности.
    """
    if isinstance(data, str):
        data = data.encode()
    return hashlib.sha256(data).hexdigest()


def list_files(directory: str) -> list[str]:
    """Рекурсивно собирает пути ко всем файлам в каталоге."""
    result: list[str] = []
    for root, _dirs, files in os.walk(directory):
        for name in files:
            full = os.path.join(root, name)
            result.append(full)
    return result


def pick_random(items: list[Any]) -> Any:
    """Выбирает случайный элемент из коллекции.

    Случайный выбор здесь не связан с криптографией или безопасностью
    (пример: случайный вопрос из списка), поэтому стандартного
    генератора ``random`` достаточно — см. обоснование подавления
    S311 в отчёте.
    """
    return random.choice(items)  # noqa: S311


def process(data: list[Any] | None) -> list[Any]:
    """Возвращает список без «ложных» значений (None, 0, '', ...).

    Исправлен баг исходной версии: ``len(data)`` на ``None`` вызывал
    ``TypeError``; теперь None корректно трактуется как пустой результат.
    """
    if not data:
        return []
    return [item for item in data if item]


def _format_total(total: float) -> str:
    """Формирует сообщение об итоговой сумме (вынесено из long_function)."""
    return f"The total is {total}"


def long_function(a: float, b: float, c: float, d: float, e: float) -> float:
    """Складывает пять чисел и печатает итог.

    Была упрощена: удалён мёртвый код (переменная ``unused``),
    убраны дублирующие print, формирование сообщения вынесено
    во вспомогательную функцию ``_format_total``.
    """
    total = a + b + c + d + e
    print(_format_total(total))
    return total
