"""Water tiles: walk-through, hurt the player after staying too long."""

from __future__ import annotations

from big_travel import settings
from big_travel.entities.player import Player
from big_travel.world.location_runtime import LocationRuntime


def update_water(player: Player, location: LocationRuntime, dt: float) -> None:
    """Count time touching water; every WATER_DAMAGE_SECONDS lose WATER_DAMAGE HP."""
    if not player.is_alive:
        return

    if not player_touches_water(player, location):
        player._water_timer = 0.0
        return

    player._water_timer += dt
    hurt_every = settings.WATER_DAMAGE_SECONDS
    while player._water_timer >= hurt_every and player.is_alive:
        player._water_timer -= hurt_every
        player.take_damage(settings.WATER_DAMAGE)


def player_touches_water(player: Player, location: LocationRuntime) -> bool:
    """True if the player hitbox overlaps any water tile."""
    tile = settings.TILE_SIZE
    tx0 = int(player.x // tile)
    tx1 = int((player.x + player.WIDTH - 0.001) // tile)
    ty0 = int(player.y // tile)
    ty1 = int((player.y + player.HEIGHT - 0.001) // tile)
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            if location.is_water(tx, ty):
                return True
    return False
