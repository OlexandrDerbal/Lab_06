from decimal import Decimal
from pathlib import Path

import pytest

from domain_app.catalog import StoreCatalog
from domain_app.models import Category, InventoryItem, Product
from domain_app.repositories import InMemoryRepository
from domain_app.value_objects import Money


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    monkeypatch.delenv("STORE_MIN_STOCK", raising=False)


@pytest.fixture(scope="session")
def yaml_text():
    return Path(__file__).with_name("default.yaml").read_text(encoding="utf-8")


@pytest.fixture
def make_item():
    def build(code=1, name="Миша", price="450.50", qty=4, category="Техніка"):
        product = Product(code, name, Category(category), Money(Decimal(price)))
        return InventoryItem(product, qty)

    return build


@pytest.fixture
def item(make_item):
    return make_item()


@pytest.fixture
def catalog(item):
    store = StoreCatalog(InMemoryRepository())
    store.add(item)
    return store


@pytest.fixture
def config_path(tmp_path, yaml_text):
    path = tmp_path / "config.yaml"
    path.write_text(yaml_text, encoding="utf-8")
    yield path
    path.unlink(missing_ok=True)
