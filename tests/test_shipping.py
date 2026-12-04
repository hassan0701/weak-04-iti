from decimal import Decimal as D

import pytest

from shipping import shipping_fee


@pytest.mark.parametrize(
    "governorate, weight, total, expected",
    [
        ("Giza", "2.0", "300.00", "50.00"),
        ("Giza", "2.01", "300.00", "60.00"),
        ("Cairo", "3.01", "300.00", "70.00"),
        ("Alexandria", "2.0", "1500.00", "0.00"),
        ("Aswan", "5.0", "1499.99", "115.00"),
        ("  GiZa ", "1.5", "100.00", "50.00"),
        ("Beheira", "4.5", "800.00", "95.00"),
    ],
)
def test_shipping_fee(governorate, weight, total, expected):
    assert shipping_fee(governorate, D(weight), D(total)) == D(expected)


def test_unknown_governorate():
    with pytest.raises(ValueError, match="UNKNOWN_GOVERNORATE"):
        shipping_fee("Paris", D("1"), D("100"))


def test_zero_weight():
    with pytest.raises(ValueError, match="INVALID_WEIGHT"):
        shipping_fee("Cairo", D("0"), D("100"))


@pytest.mark.parametrize(
    "governorate, weight, error_code",
    [
        ("Paris", "1", "UNKNOWN_GOVERNORATE"),
        ("Cairo", "0", "INVALID_WEIGHT"),
    ],
)
def test_validation_precedes_free_shipping(governorate, weight, error_code):
    with pytest.raises(ValueError, match=error_code):
        shipping_fee(governorate, D(weight), D("1500.00"))
