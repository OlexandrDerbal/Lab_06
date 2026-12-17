from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock, Mock, create_autospec

import pytest

from domain_app.catalog import StoreCatalog
from domain_app.models import Cart, Customer, InsufficientStock, StockError
from domain_app.pricing import DiscountPolicy
from domain_app.protocols import Notifier, Repository
from domain_app.provider import ProviderError, StockProvider, refresh
from domain_app.services import CheckoutService
from domain_app.value_objects import Money


class FakeRepository:
    def __init__(self):
        self.items = {}

    def add(self, item):
        if item.id in self.items:
            raise ValueError("Повторний код")
        self.items[item.id] = item

    def get(self, code):
        return self.items[code]

    def all(self):
        return tuple(self.items.values())


def test_mock_repository(item):
    repo = Mock(spec=Repository)
    repo.get.return_value = item
    store = StoreCatalog(repo)
    store.add(item)
    repo.add.assert_called_once_with(item)
    assert store.get(1) is item
    repo.get.assert_called_once_with(1)


def test_fake_repository(item):
    repo = FakeRepository()
    store = StoreCatalog(repo)
    store.add(item)
    assert store.get(1) is item
    assert store.search() == [item.product]
    with pytest.raises(ValueError):
        store.add(item)


@pytest.fixture
def purchase(catalog, item):
    policy = create_autospec(DiscountPolicy, instance=True, spec_set=True)
    notifier = Mock(spec=Notifier)
    cart = Cart(Customer(1, "Олександр"))
    cart.add(item.product, 2)
    return CheckoutService(catalog, policy, notifier), cart, policy, notifier


def test_success(purchase, item):
    service, cart, policy, notifier = purchase
    policy.apply.return_value = Money(Decimal("810.90"))
    assert service.checkout(cart) == Money(Decimal("810.90"))
    policy.apply.assert_called_once_with(Money(Decimal("901")))
    notifier.send.assert_called_once_with("Олександр, до сплати 810.90 грн")
    assert not cart and item.quantity == 2


def test_pricing_failure(purchase, item):
    service, cart, policy, notifier = purchase
    policy.apply.side_effect = TimeoutError("Знижка недоступна")
    with pytest.raises(TimeoutError, match="недоступна"):
        service.checkout(cart)
    policy.apply.assert_called_once_with(cart.total)
    notifier.send.assert_not_called()
    assert item.quantity == 4 and cart[1].units == 2


def test_shortage_skips_price_and_notification(purchase, item):
    service, cart, policy, notifier = purchase
    item.quantity = 1
    with pytest.raises(InsufficientStock):
        service.checkout(cart)
    policy.apply.assert_not_called()
    notifier.send.assert_not_called()
    assert item.quantity == 1


def test_changed_price(purchase, catalog, make_item):
    service, cart, policy, notifier = purchase
    other = make_item(price="30").product
    with pytest.raises(ValueError, match="код"):
        cart.add(other, 1)
    new_cart = Cart(cart.customer)
    new_cart.add(other, 1)
    with pytest.raises(ValueError, match="змінилися"):
        service.checkout(new_cart)
    notifier.send.assert_not_called()


def test_empty_cart_is_rejected(purchase):
    service, _, policy, notifier = purchase
    cart = MagicMock(spec=Cart)
    cart.__len__.return_value = 0
    with pytest.raises(ValueError, match="порожній"):
        service.checkout(cart)
    policy.apply.assert_not_called()


@pytest.mark.asyncio
async def test_provider_success(item):
    provider = AsyncMock(spec=StockProvider)
    provider.available.return_value = 7
    assert await refresh(item, provider) == 7
    provider.available.assert_awaited_once_with(1)
    assert item.quantity == 7


@pytest.mark.asyncio
async def test_provider_timeout(item):
    provider = AsyncMock(spec=StockProvider)
    provider.available.side_effect = TimeoutError()
    with pytest.raises(ProviderError) as exc:
        await refresh(item, provider)
    assert isinstance(exc.value.__cause__, TimeoutError)
    provider.available.assert_awaited_once_with(1)
    assert item.quantity == 4


@pytest.mark.asyncio
async def test_provider_negative(item):
    provider = AsyncMock(spec=StockProvider)
    provider.available.return_value = -1
    with pytest.raises(StockError):
        await refresh(item, provider)
    assert item.quantity == 4
