"""Тесты legacy-модуля после рефакторинга.

Проверяют исправленное поведение (SHA-256, валидация скидки,
отсутствие разделяемого дефолтного аккумулятора) и граничные случаи,
которые раньше не были покрыты.
"""

import pytest

from src.legacy_module import calculate_discount, compute_hash, process

SHA256_ABC = "ba7816bf8f01cfea414140de5dae2223" "b00361a396177a9cb410ff61f20015ad"


def test_calculate_discount_basic():
    assert calculate_discount(100, 10) == pytest.approx(90.0)


def test_calculate_discount_zero_discount():
    assert calculate_discount(100, 0) == pytest.approx(100.0)


def test_calculate_discount_full_discount():
    assert calculate_discount(250, 100) == pytest.approx(0.0)


def test_calculate_discount_none_price():
    assert calculate_discount(None) == 0


def test_calculate_discount_too_large():
    with pytest.raises(ValueError, match="discount"):
        calculate_discount(100, 150)


def test_calculate_discount_negative():
    with pytest.raises(ValueError, match="discount"):
        calculate_discount(100, -5)


def test_explicit_items_list_is_used():
    items: list[float] = []
    calculate_discount(100, 10, items)
    assert items == [100]


def test_default_accumulator_not_shared():
    """Дефолтный аккумулятор не разделяется между вызовами (B006)."""
    calculate_discount(100, 10)
    calculate_discount(200, 20)
    defaults = calculate_discount.__defaults__
    assert defaults is None or defaults[1] in (None, [])


def test_compute_hash_str():
    assert compute_hash("abc") == SHA256_ABC


def test_compute_hash_bytes():
    assert compute_hash(b"abc") == SHA256_ABC


def test_process_empty():
    assert process([]) == []


def test_process_none():
    """Раньше process(None) падал с TypeError из-за len(None)."""
    assert process(None) == []


def test_process_filters_falsy():
    assert process([0, 1, "", "a", None, 2]) == [1, "a", 2]
