"""Демонстрація сили тверджень поза основним каталогом tests."""

from decimal import Decimal

import pytest

from domain_app.pricing import PercentageDiscount
from domain_app.value_objects import Money


def test_discount_weak():
    PercentageDiscount(10).apply(Money(Decimal("100")))


def test_discount_strong():
    result = PercentageDiscount(10).apply(Money(Decimal("100")))
    assert result.amount == pytest.approx(Decimal("90"))
