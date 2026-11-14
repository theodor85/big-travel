"""Platformer physics: gravity, jump, solid tiles."""

from __future__ import annotations

import math

from big_travel import settings
from big_travel.entities.player import Player
from big_travel.input.controls import ControlState
from big_travel.systems.combat import apply_fall_damage
from big_travel.world.location_runtime import LocationRuntime

GRAVITY = 900.0
MOVE_SPEED = 110.0
# Base upward speed; peak height grows with player.jump_bonus_tiles.
BASE_JUMP_SPEED = -260.0
MAX_FALL = 420.0


def jump_speed_for(jump_bonus_tiles: int) -> float:
    """Jump velocity so peak height is base peak + bonus tiles."""
    base_height = (BASE_JUMP_SPEED * BASE_JUMP_SPEED) / (2.0 * GRAVITY)
    height = base_height + max(0, jump_bonus_tiles) * settings.TILE_SIZE
    return -math.sqrt(2.0 * GRAVITY * height)


def update_physics(
    player: Player,
    location: LocationRuntime,
    controls: ControlState,
    dt: float,
) -> None:
    # Horizontal intent.
    move = 0.0
    if controls.left:
        move -= 1.0
    if controls.right:
        move += 1.0
    player.vx = move * MOVE_SPEED
    if move != 0.0:
        player.facing = 1 if move > 0 else -1

    if controls.jump and player.on_ground:
        player.vy = jump_speed_for(player.jump_bonus_tiles)
        player.on_ground = False
        player.fall_distance = 0.0

    player.vy = min(player.vy + GRAVITY * dt, MAX_FALL)

    _move_axis(player, location, player.vx * dt, 0.0)

    y_before = player.y
    was_on_ground = player.on_ground
    _move_axis(player, location, 0.0, player.vy * dt)

    # Count only downward travel while airborne; on landing, apply fall damage.
    if player.y > y_before:
        player.fall_distance += player.y - y_before
    if player.on_ground and not was_on_ground:
        apply_fall_damage(player, player.fall_distance)
        player.fall_distance = 0.0
    elif player.on_ground:
        player.fall_distance = 0.0


def _move_axis(
    player: Player,
    location: LocationRuntime,
    dx: float,
    dy: float,
) -> None:
    player.x += dx
    player.y += dy

    left = player.x
    right = player.x + player.WIDTH
    top = player.y
    bottom = player.y + player.HEIGHT

    tile = settings.TILE_SIZE
    tx0 = int(left // tile)
    tx1 = int((right - 0.001) // tile)
    ty0 = int(top // tile)
    ty1 = int((bottom - 0.001) // tile)

    if dy != 0.0:
        player.on_ground = False

    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            if not location.is_solid(tx, ty):
                continue
            tile_l = tx * tile
            tile_r = tile_l + tile
            tile_t = ty * tile
            tile_b = tile_t + tile

            if dx > 0:
                player.x = tile_l - player.WIDTH
                player.vx = 0.0
            elif dx < 0:
                player.x = tile_r
                player.vx = 0.0
            elif dy > 0:
                player.y = tile_t - player.HEIGHT
                player.vy = 0.0
                player.on_ground = True
            elif dy < 0:
                player.y = tile_b
                player.vy = 0.0

            # Refresh AABB after a correction so chained tiles stay consistent.
            left = player.x
            right = player.x + player.WIDTH
            top = player.y
            bottom = player.y + player.HEIGHT
