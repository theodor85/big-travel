"""Pickup / NPC interact. Medkits/food apply on touch; storables go to inventory."""

from __future__ import annotations

from dataclasses import dataclass

from big_travel.entities.item import Item
from big_travel.entities.player import Player
from big_travel.world.location_runtime import LocationRuntime


@dataclass
class PickupResult:
    upgrade: Item | None = None
    inventory_full: bool = False


def apply_item_pickups(player: Player, location: LocationRuntime) -> PickupResult:
    """Collect overlapping items.

    Medkits/food apply immediately. Storables fill inventory slots.
    An upgrade power point is marked collected and returned for a choice UI.
    """
    result = PickupResult()
    for item in location.items:
        if item.collected:
            continue
        if not _overlaps(player, item):
            continue
        if item.is_upgrade:
            item.collected = True
            result.upgrade = item
            return result
        if item.heal_amount > 0:
            item.collected = True
            player.heal(item.heal_amount)
            continue
        if item.satiety_amount > 0:
            item.collected = True
            player.feed(item.satiety_amount)
            continue
        if item.is_storable:
            if player.inventory.add(item.item_id):
                item.collected = True
            else:
                result.inventory_full = True
            continue
    return result


def _overlaps(player: Player, item: Item) -> bool:
    return (
        player.x < item.x + item.WIDTH
        and player.x + player.WIDTH > item.x
        and player.y < item.y + item.HEIGHT
        and player.y + player.HEIGHT > item.y
    )
