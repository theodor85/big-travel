"""Harvest walk-through flax into a flax-ear drop. Key: 1."""

from __future__ import annotations

from big_travel import settings
from big_travel.entities.player import Player
from big_travel.world.location_runtime import LocationRuntime


def try_harvest_flax(player: Player, location: LocationRuntime) -> bool:
    """If flax is under the player or on the tile ahead, turn it into a flax ear.

    Returns True when harvest happened, so inventory actions stay unused.
    """
    tile = _harvest_tile(player, location)
    if tile is None:
        return False
    tx, ty = tile
    return location.harvest_flax(tx, ty) is not None


def _harvest_tile(
    player: Player, location: LocationRuntime
) -> tuple[int, int] | None:
    """Prefer flax the player stands in; otherwise the tile ahead, like chopping."""
    standing = _flax_under_player(player, location)
    if standing is not None:
        return standing
    ahead = _ahead_tile(player)
    if location.is_flax(*ahead):
        return ahead
    return None


def _flax_under_player(
    player: Player, location: LocationRuntime
) -> tuple[int, int] | None:
    tile = settings.TILE_SIZE
    tx0 = int(player.x // tile)
    tx1 = int((player.x + player.WIDTH - 0.001) // tile)
    ty0 = int(player.y // tile)
    ty1 = int((player.y + player.HEIGHT - 0.001) // tile)
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            if location.is_flax(tx, ty):
                return tx, ty
    return None


def _ahead_tile(player: Player) -> tuple[int, int]:
    """Tile one step in the facing direction, at the player's feet row."""
    feet_tx = int((player.x + player.WIDTH / 2) // settings.TILE_SIZE)
    feet_ty = int((player.y + player.HEIGHT - 1) // settings.TILE_SIZE)
    ahead_tx = feet_tx + (1 if player.facing >= 0 else -1)
    return ahead_tx, feet_ty
