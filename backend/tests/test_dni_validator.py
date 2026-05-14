import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.dni_validator import (
    validate_dni_format,
    validate_dni_range,
    validate_birth_date,
    validate_gender,
    compute_dni_score,
    clean_dni,
)


def test_dni_format_valid():
    assert validate_dni_format("12345678")
    assert validate_dni_format("1234567")
    assert validate_dni_format("12.345.678")
    assert validate_dni_format("12-345-678")
    assert validate_dni_format("12 345 678")


def test_dni_format_invalid():
    assert not validate_dni_format("123456")
    assert not validate_dni_format("123456789")
    assert not validate_dni_format("abcdefgh")
    assert not validate_dni_format("")


def test_dni_range():
    assert validate_dni_range("12345678")
    assert validate_dni_range("1000000")
    assert not validate_dni_range("999999")
    assert not validate_dni_range("100000000")


def test_clean_dni():
    assert clean_dni("12.345.678") == "12345678"
    assert clean_dni("12-345-678") == "12345678"
    assert clean_dni("12 345 678") == "12345678"


def test_birth_date():
    assert validate_birth_date("01/01/1990")
    assert validate_birth_date("15-06-1985")
    assert validate_birth_date("20.03.2000")
    assert not validate_birth_date("1990/01/01")
    assert not validate_birth_date("abc")


def test_gender():
    assert validate_gender("M")
    assert validate_gender("F")
    assert validate_gender("X")
    assert validate_gender("MASCULINO")
    assert validate_gender("femenino")
    assert not validate_gender("Z")
    assert not validate_gender("OTHER")


def test_compute_score_perfect():
    score = compute_dni_score("12345678", "01/01/1990", "M")
    assert score == 1.0


def test_compute_score_bad_dni():
    score = compute_dni_score("123", "01/01/1990", "M")
    assert score < 1.0


def test_compute_score_no_optional():
    score = compute_dni_score("12345678", None, None)
    assert score == 1.0


if __name__ == "__main__":
    tests = [
        test_dni_format_valid,
        test_dni_format_invalid,
        test_dni_range,
        test_clean_dni,
        test_birth_date,
        test_gender,
        test_compute_score_perfect,
        test_compute_score_bad_dni,
        test_compute_score_no_optional,
    ]
    for test in tests:
        try:
            test()
            print(f"  OK  {test.__name__}")
        except AssertionError as e:
            print(f"  FAIL {test.__name__}: {e}")
    print(f"\n{len(tests)} tests ejecutados")
