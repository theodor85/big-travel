"""Campfires: light a dropped log, burn, heal nearby, spread to one log."""

from __future__ import annotations

import random
from typing import Any

from big_travel import settings
from big_travel.entities.item import Item
from big_travel.entities.player import Player
from big_travel.world.location_runtime import Campfire, LocationRuntime
from big_travel.world.session import Session


def ahead_tile(player: Player) -> tuple[int, int]:
    """Tile one step in the facing direction, at the player's feet row."""
    feet_tx = int((player.x + player.WIDTH / 2) // settings.TILE_SIZE)
    feet_ty = int((player.y + player.HEIGHT - 1) // settings.TILE_SIZE)
    ahead_tx = feet_tx + (1 if player.facing >= 0 else -1)
    return ahead_tx, feet_ty


def try_light_log_ahead(player: Player, location: LocationRuntime) -> bool:
    """If a log sits on the tile ahead, turn it into a campfire."""
    tx, ty = ahead_tile(player)
    return location.light_log_at(tx, ty)


def update_campfires(
    location: LocationRuntime,
    player: Player,
    session: Session,
    active_location_id: str,
    dt: float,
) -> None:
    """Advance burning on the active map and on stored maps; heal the player."""
    _tick_runtime(location, dt)
    _tick_idle_snapshots(session, active_location_id, dt)
    _heal_player(location, player, dt)


def _tick_runtime(location: LocationRuntime, dt: float) -> None:
    fires = [
        {"tile_x": fire.tile_x, "tile_y": fire.tile_y, "remaining": fire.remaining}
        for fire in location.campfires
    ]
    logs = [
        item
        for item in location.items
        if (not item.collected) and item.item_id == "log"
    ]
    _advance_fires(fires, logs, dt, consume_log=_consume_runtime_log)
    location.campfires = [
        Campfire(int(raw["tile_x"]), int(raw["tile_y"]), remaining=float(raw["remaining"]))
        for raw in fires
        if float(raw["remaining"]) > 0
    ]


def _consume_runtime_log(log: Item) -> None:
    log.collected = True


def _tick_idle_snapshots(session: Session, active_location_id: str, dt: float) -> None:
    for location_id, snapshot in session.snapshot_items():
        if location_id == active_location_id:
            continue
        if not isinstance(snapshot, dict):
            continue
        _tick_snapshot(snapshot, dt)


def _tick_snapshot(snapshot: dict[str, Any], dt: float) -> None:
    fires_raw = snapshot.get("campfires")
    if not fires_raw:
        return
    fires: list[dict[str, Any]] = []
    for raw in fires_raw:
        if not isinstance(raw, dict):
            continue
        fires.append(
            {
                "tile_x": int(raw["tile_x"]),
                "tile_y": int(raw["tile_y"]),
                "remaining": float(raw.get("remaining", settings.CAMPFIRE_BURN_SECONDS)),
            }
        )
    drops = [
        raw
        for raw in (snapshot.get("dropped_items") or [])
        if isinstance(raw, dict)
    ]
    logs = [raw for raw in drops if str(raw.get("item_id", "")) == "log"]
    _advance_fires(fires, logs, dt, consume_log=lambda log: drops.remove(log))
    snapshot["campfires"] = [
        raw for raw in fires if float(raw["remaining"]) > 0
    ]
    snapshot["dropped_items"] = drops


def _advance_fires(
    fires: list[dict[str, Any]],
    logs: list[Any],
    dt: float,
    consume_log,
) -> None:
    if dt <= 0 or not fires:
        return
    for fire in fires:
        fire["remaining"] = float(fire["remaining"]) - dt

    guard = 0
    while guard < 1000:
        guard += 1
        expired = [fire for fire in fires if float(fire["remaining"]) <= 0]
        if not expired:
            break
        for fire in expired:
            leftover = float(fire["remaining"])
            fires.remove(fire)
            chosen = _nearest_log(fire, logs)
            if chosen is None:
                continue
            logs.remove(chosen)
            consume_log(chosen)
            fires.append(
                {
                    "tile_x": int(_log_tile(chosen)[0]),
                    "tile_y": int(_log_tile(chosen)[1]),
                    "remaining": float(settings.CAMPFIRE_BURN_SECONDS) + leftover,
                }
            )


def _nearest_log(fire: dict[str, Any], logs: list[Any]) -> Any | None:
    """One log in radius 3; closest on screen; random if several share that distance."""
    radius = settings.CAMPFIRE_RADIUS_TILES
    fx = int(fire["tile_x"])
    fy = int(fire["tile_y"])
    in_range: list[Any] = []
    for log in logs:
        lx, ly = _log_tile(log)
        if max(abs(lx - fx), abs(ly - fy)) <= radius:
            in_range.append(log)
    if not in_range:
        return None

    def pixel_dist2(log: Any) -> float:
        lx, ly = _log_tile(log)
        dx = (lx - fx) * settings.TILE_SIZE
        dy = (ly - fy) * settings.TILE_SIZE
        return float(dx * dx + dy * dy)

    best = min(pixel_dist2(log) for log in in_range)
    tied = [log for log in in_range if pixel_dist2(log) == best]
    return random.choice(tied)


def _log_tile(log: Any) -> tuple[int, int]:
    if isinstance(log, Item):
        return log.tile_x, log.tile_y
    return int(log["tile_x"]), int(log["tile_y"])


def _heal_player(location: LocationRuntime, player: Player, dt: float) -> None:
    if not player.is_alive or not location.campfires:
        player._campfire_regen_timer = 0.0
        return
    if not _player_in_any_fire_radius(player, location):
        player._campfire_regen_timer = 0.0
        return
    player._campfire_regen_timer += dt
    every = settings.CAMPFIRE_HEAL_SECONDS
    while player._campfire_regen_timer >= every:
        player._campfire_regen_timer -= every
        player.heal(1)


def _player_in_any_fire_radius(player: Player, location: LocationRuntime) -> bool:
    radius = settings.CAMPFIRE_RADIUS_TILES
    px = int(player.center_x // settings.TILE_SIZE)
    py = int(player.center_y // settings.TILE_SIZE)
    for fire in location.campfires:
        if max(abs(px - fire.tile_x), abs(py - fire.tile_y)) <= radius:
            return True
    return False
