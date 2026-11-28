"""Inventory gameplay: drop selected item one tile ahead if free."""

from __future__ import annotations

from big_travel import settings
from big_travel.entities.inventory import Inventory
from big_travel.entities.player import Player
from big_travel.world.location_runtime import LocationRuntime

__all__ = ["Inventory", "drop_item_near_player", "try_drop_selected"]


def _drop_tile(player: Player, location: LocationRuntime) -> tuple[int, int] | None:
    """Prefer one step ahead; fall back to the tile under the player's feet."""
    feet_tx = int((player.x + player.WIDTH / 2) // settings.TILE_SIZE)
    feet_ty = int((player.y + player.HEIGHT - 1) // settings.TILE_SIZE)
    ahead_tx = feet_tx + (1 if player.facing >= 0 else -1)
    ahead_ty = feet_ty

    for tx, ty in ((ahead_tx, ahead_ty), (feet_tx, feet_ty)):
        if tx < 0 or ty < 0 or tx >= location.width or ty >= location.height:
            continue
        if location.is_solid(tx, ty):
            continue
        return tx, ty
    return None


def try_drop_selected(player: Player, location: LocationRuntime) -> bool:
    """Drop selected inventory item one step in facing direction.

    Returns False if the slot is empty or the target tile is blocked / off-map.
    """
    item_id = player.inventory.selected_item()
    if item_id is None:
        return False
    tile = _drop_tile(player, location)
    if tile is None:
        return False
    player.inventory.take_selected()
    location.spawn_dropped_item(item_id, tile[0], tile[1])
    return True


def drop_item_near_player(
    player: Player,
    location: LocationRuntime,
    item_id: str,
) -> bool:
    """Spawn a world drop near the player (craft leftover). Return False if no tile."""
    tile = _drop_tile(player, location)
    if tile is None:
        return False
    location.spawn_dropped_item(item_id, tile[0], tile[1])
    return True
