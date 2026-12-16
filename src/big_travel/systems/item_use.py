"""Use the held inventory item (selected slot = in hands). Key: 1."""

from __future__ import annotations

from dataclasses import dataclass

from big_travel import settings
from big_travel.entities.player import Player
from big_travel.world.location_runtime import LocationRuntime

MSG_EMPTY_HANDS = "В руках ничего"
MSG_CANNOT_USE = "Этим нельзя действовать"
MSG_CANNOT_BUILD = "Здесь нельзя построить стену"


@dataclass(frozen=True)
class UseResult:
    ok: bool
    message: str | None = None


def try_use_held(player: Player, location: LocationRuntime) -> UseResult:
    """Dispatch action for the item currently in hands."""
    item_id = player.inventory.selected_item()
    if item_id is None:
        return UseResult(False, MSG_EMPTY_HANDS)
    if item_id == "stone_bag":
        return _use_stone_bag(player, location)
    return UseResult(False, MSG_CANNOT_USE)


def _ahead_tile(player: Player) -> tuple[int, int]:
    """Tile one step in the facing direction, at the player's feet row."""
    feet_tx = int((player.x + player.WIDTH / 2) // settings.TILE_SIZE)
    feet_ty = int((player.y + player.HEIGHT - 1) // settings.TILE_SIZE)
    ahead_tx = feet_tx + (1 if player.facing >= 0 else -1)
    return ahead_tx, feet_ty


def _use_stone_bag(player: Player, location: LocationRuntime) -> UseResult:
    tx, ty = _ahead_tile(player)
    if not location.can_build_solid(tx, ty):
        return UseResult(False, MSG_CANNOT_BUILD)
    if player.inventory.take_selected() is None:
        return UseResult(False, MSG_EMPTY_HANDS)
    location.place_built_solid(tx, ty)
    return UseResult(True)
