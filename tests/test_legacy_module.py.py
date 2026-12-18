"""Минимальные тесты, чтобы зафиксировать текущее поведение.

Тесты НЕ покрывают все проблемы legacy-модуля — это задача лабораторной.
"""

import pytest

from src.legacy_module import calculate_discount, compute_hash, process


def test_calculate_discount_basic():
    assert calculate_discount(100, 10) == pytest.approx(90.0)


def test_calculate_discount_none_price():
    assert calculate_discount(None) == 0


def test_compute_hash_str():
    assert compute_hash("abc") == "900150983cd24fb0d6963f7d28e17f72"


def test_process_empty():
    assert process([]) == []