"""Passive satiety drain and full-satiety HP regen."""

from __future__ import annotations

from big_travel import settings
from big_travel.entities.player import Player


def update_satiety(player: Player, dt: float) -> None:
    """Drain satiety on a timer; if full, periodically restore 1 HP (capped)."""
    if not player.is_alive:
        return

    if not settings.USE_CHEATS:
        player._satiety_drain_timer += dt
        drain_every = settings.SATIETY_DRAIN_SECONDS
        while player._satiety_drain_timer >= drain_every and player.satiety > 0:
            player._satiety_drain_timer -= drain_every
            player.drain_satiety(1)
            if player.satiety <= 0:
                return

    if player.satiety < player.max_satiety:
        player._full_satiety_regen_timer = 0.0
        return

    player._full_satiety_regen_timer += dt
    regen_every = settings.SATIETY_FULL_HP_REGEN_SECONDS
    while (
        player._full_satiety_regen_timer >= regen_every
        and player.satiety >= player.max_satiety
    ):
        player._full_satiety_regen_timer -= regen_every
        player.heal(1)
