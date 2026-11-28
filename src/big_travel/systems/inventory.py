"""Inventory gameplay: drop selected item one tile ahead if free."""

from __future__ import annotations

from big_travel import settings
from big_travel.entities.inventory import Inventory
from big_travel.entities.player import Player
from big_travel.world.location_runtime import LocationRuntime

__all__ = ["Inventory", "try_drop_selected"]


def try_drop_selected(player: Player, location: LocationRuntime) -> bool:
    """Drop selected inventory item one step in facing direction.

    Returns False if the slot is empty or the target tile is blocked / off-map.
    """
    item_id = player.inventory.selected_item()
    if item_id is None:
        return False

    feet_tx = int((player.x + player.WIDTH / 2) // settings.TILE_SIZE)
    feet_ty = int((player.y + player.HEIGHT - 1) // settings.TILE_SIZE)
    tx = feet_tx + (1 if player.facing >= 0 else -1)
    ty = feet_ty

    if tx < 0 or ty < 0 or tx >= location.width or ty >= location.height:
        return False
    if location.is_solid(tx, ty):
        return False

    player.inventory.take_selected()
    location.spawn_dropped_item(item_id, tx, ty)
    return True
