"""Отримання залишку з асинхронного джерела."""

from typing import Protocol

from .models import InventoryItem, StockError


class StockProvider(Protocol):
    async def available(self, code: int) -> int: ...


class ProviderError(StockError):
    """Постачальник не відповів."""


async def refresh(item: InventoryItem, provider: StockProvider) -> int:
    try:
        units = await provider.available(item.id)
    except TimeoutError as error:
        raise ProviderError("Перевищено час очікування") from error
    item.quantity = units
    return units
