"""Player inventory with slot count from settings. Stub."""

from __future__ import annotations

from big_travel import settings


class Inventory:
    def __init__(self, slots: int | None = None) -> None:
        self.slots = slots if slots is not None else settings.INVENTORY_SLOTS
        self.items: list[str | None] = [None] * self.slots

    def add(self, item_id: str) -> bool:
        """Return True if placed into a free slot."""
        raise NotImplementedError("Inventory.add")
