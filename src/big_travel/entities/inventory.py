"""Player inventory state: one item per slot, base size from settings."""

from __future__ import annotations

from big_travel import settings


class Inventory:
    def __init__(self, slots: int | None = None) -> None:
        self.slots = slots if slots is not None else settings.INVENTORY_SLOTS
        self.items: list[str | None] = [None] * self.slots
        self.selected = 0

    @property
    def is_full(self) -> bool:
        return all(slot is not None for slot in self.items)

    def add(self, item_id: str) -> bool:
        """Place into the first free slot. Return True if stored."""
        for index, slot in enumerate(self.items):
            if slot is None:
                self.items[index] = item_id
                return True
        return False

    def selected_item(self) -> str | None:
        if not self.items:
            return None
        self._clamp_selected()
        return self.items[self.selected]

    def take_selected(self) -> str | None:
        """Remove and return the selected slot's item, or None if empty."""
        item_id = self.selected_item()
        if item_id is None:
            return None
        self.items[self.selected] = None
        return item_id

    def select_delta(self, delta: int) -> None:
        if self.slots <= 0 or delta == 0:
            return
        self.selected = (self.selected + delta) % self.slots

    def expand(self) -> None:
        """Power-point upgrade: +1 slot."""
        self.slots += 1
        self.items.append(None)

    def clear_items(self) -> None:
        """Empty all slots; keep slot count (after death)."""
        self.items = [None] * self.slots
        self._clamp_selected()

    def to_dict(self) -> dict:
        return {
            "slots": self.slots,
            "items": list(self.items),
            "selected": self.selected,
        }

    def apply_dict(self, data: dict) -> None:
        self.slots = int(data.get("slots", settings.INVENTORY_SLOTS))
        raw = list(data.get("items") or [])
        self.items = [None] * self.slots
        for index in range(min(self.slots, len(raw))):
            value = raw[index]
            self.items[index] = None if value is None else str(value)
        self.selected = int(data.get("selected", 0))
        self._clamp_selected()

    def _clamp_selected(self) -> None:
        if self.slots <= 0:
            self.selected = 0
            return
        self.selected = max(0, min(self.slots - 1, self.selected))
