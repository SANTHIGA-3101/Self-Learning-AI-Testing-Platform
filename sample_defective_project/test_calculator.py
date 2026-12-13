import pytest
from calculator import divide, is_even, calculate_discount, normalize_username

def test_divide_normal():
    assert divide(8, 2) == 4

def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        divide(5, 0)

def test_is_even_true():
    assert is_even(4) is True

def test_is_even_false():
    assert is_even(5) is False

def test_discount():
    assert calculate_discount(100, 10) == 90

def test_normalize_username():
    assert normalize_username("  Harini ") == "harini"
