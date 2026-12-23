"""Pickable world item (medkit, food, upgrade, storable stick/stone/log/flax, drops)."""

from __future__ import annotations

from big_travel import settings


class Item:
    WIDTH = 10
    HEIGHT = 10

    def __init__(
        self,
        item_id: str,
        tile_x: int,
        tile_y: int,
        *,
        heal_amount: int = 0,
        satiety_amount: int = 0,
        is_upgrade: bool = False,
        drop_id: int | None = None,
    ) -> None:
        self.item_id = item_id
        self.tile_x = tile_x
        self.tile_y = tile_y
        # Center a small pickup box inside the tile.
        self.x = float(tile_x * settings.TILE_SIZE + (settings.TILE_SIZE - self.WIDTH) / 2)
        self.y = float(tile_y * settings.TILE_SIZE + (settings.TILE_SIZE - self.HEIGHT) / 2)
        self.heal_amount = heal_amount
        self.satiety_amount = satiety_amount
        self.is_upgrade = is_upgrade
        self.drop_id = drop_id
        self.collected = False

    @property
    def is_dropped(self) -> bool:
        return self.drop_id is not None

    @property
    def is_storable(self) -> bool:
        """Goes into inventory (stick, stone, log, flax ear, thread, …), not used on touch."""
        return (
            not self.is_upgrade
            and self.heal_amount == 0
            and self.satiety_amount == 0
        )

    @property
    def key(self) -> str:
        """Stable id for session snapshots."""
        if self.drop_id is not None:
            return f"drop:{self.drop_id}"
        return f"{self.tile_x},{self.tile_y}"
