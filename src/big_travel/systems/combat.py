"""Damage rules: contact from enemies, fall from height."""

from __future__ import annotations

from big_travel import settings
from big_travel.entities.player import Player

# Falls of this many tiles or fewer are safe at jump bonus 0 (normal jump lands soft).
BASE_SAFE_FALL_TILES = 2


def apply_contact_damage() -> None:
    raise NotImplementedError("apply_contact_damage")


def apply_fall_damage(player: Player, fall_distance_px: float) -> None:
    """Hurt the player if they fell more than their safe fall (base + jump upgrades)."""
    safe_tiles = BASE_SAFE_FALL_TILES + player.jump_bonus_tiles
    fallen_tiles = int(fall_distance_px // settings.TILE_SIZE)
    if fallen_tiles <= safe_tiles:
        return
    damage = fallen_tiles - safe_tiles
    player.take_damage(damage)
