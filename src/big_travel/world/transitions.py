"""Full unload/load transition between locations."""

from __future__ import annotations

from dataclasses import dataclass

from big_travel import settings
from big_travel.entities.player import Player
from big_travel.world.location_runtime import LocationRuntime


@dataclass(frozen=True)
class TransitionRequest:
    target_location_id: str
    entry: str


def request_transition(target_location_id: str, entry: str) -> TransitionRequest:
    """Build a transition request (applied by the app/world layer)."""
    return TransitionRequest(target_location_id=target_location_id, entry=entry)


def check_transition(
    player: Player,
    location: LocationRuntime,
) -> TransitionRequest | None:
    """Return a transition if the player touches an exit tile or walks off a bound edge."""
    for exit_marker in location.exits:
        if _overlaps_tile(player, exit_marker.x, exit_marker.y):
            return request_transition(exit_marker.target_location_id, exit_marker.entry)

    edge = _crossed_edge(player, location)
    if edge is None:
        return None
    bind = location.edge_binds.get(edge)
    if bind is None:
        return None
    target = str(bind.get("location", ""))
    if not target:
        return None
    entry = str(bind.get("entry", "default"))
    return request_transition(target, entry)


def _overlaps_tile(player: Player, tile_x: int, tile_y: int) -> bool:
    tile = settings.TILE_SIZE
    left = tile_x * tile
    top = tile_y * tile
    return (
        player.x < left + tile
        and player.x + player.WIDTH > left
        and player.y < top + tile
        and player.y + player.HEIGHT > top
    )


def _crossed_edge(player: Player, location: LocationRuntime) -> str | None:
    if player.x + player.WIDTH <= 0:
        return "edge.left"
    if player.x >= location.pixel_width:
        return "edge.right"
    if player.y + player.HEIGHT <= 0:
        return "edge.top"
    if player.y >= location.pixel_height:
        return "edge.bottom"
    return None
