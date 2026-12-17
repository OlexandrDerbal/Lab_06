from decimal import Decimal

import pytest

from domain_app.models import CartItem
from domain_app.value_objects import Money
from reliable_importer.config import validate_config
from reliable_importer.exceptions import ConfigError
from stream_processor.parsers import Stats, validate


def test_negative_multiplication():
    with pytest.raises(ValueError):
        Money(Decimal("10")) * -1


def test_bad_percent_on_money():
    with pytest.raises(ValueError):
        Money(Decimal("10")).discounted(120)


def test_zero_cart_line(item):
    with pytest.raises(ValueError):
        CartItem(item.product, 0)


def test_missing_section(tmp_path):
    with pytest.raises(ConfigError, match="ключі"):
        validate_config({"version": 1}, tmp_path / "config.yaml")


def test_zero_id_is_rejected():
    stats = Stats()
    assert list(validate([(0, "А", "Б", Decimal(10), 1)], stats)) == []
    assert stats.invalid == 1
