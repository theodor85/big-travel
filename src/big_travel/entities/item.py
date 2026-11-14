"""Pickable world item (medkit, food, upgrade power point)."""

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
        self.collected = False

    @property
    def key(self) -> str:
        """Stable id for session snapshots (tile on this map)."""
        return f"{self.tile_x},{self.tile_y}"
