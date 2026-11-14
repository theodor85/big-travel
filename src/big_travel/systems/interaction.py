"""Pickup / NPC interact. Medkits/food apply on touch; upgrades open a choice."""

from __future__ import annotations

from big_travel.entities.item import Item
from big_travel.entities.player import Player
from big_travel.world.location_runtime import LocationRuntime


def apply_item_pickups(player: Player, location: LocationRuntime) -> Item | None:
    """Collect overlapping items.

    Medkits/food apply immediately. An upgrade power point is marked collected
    and returned so the app loop can pause for a choice.
    """
    for item in location.items:
        if item.collected:
            continue
        if not _overlaps(player, item):
            continue
        item.collected = True
        if item.is_upgrade:
            return item
        if item.heal_amount > 0:
            player.heal(item.heal_amount)
        if item.satiety_amount > 0:
            player.feed(item.satiety_amount)
    return None


def _overlaps(player: Player, item: Item) -> bool:
    return (
        player.x < item.x + item.WIDTH
        and player.x + player.WIDTH > item.x
        and player.y < item.y + item.HEIGHT
        and player.y + player.HEIGHT > item.y
    )
