"""Power-point upgrades: health, satiety, or jump."""

from __future__ import annotations

from big_travel.entities.player import Player

CHOICE_HEALTH = "health"
CHOICE_SATIETY = "satiety"
CHOICE_JUMP = "jump"


def apply_upgrade_choice(player: Player, choice: str) -> None:
    if choice == CHOICE_HEALTH:
        player.upgrade_health()
    elif choice == CHOICE_SATIETY:
        player.upgrade_satiety()
    elif choice == CHOICE_JUMP:
        player.upgrade_jump()
    else:
        raise ValueError(f"unknown upgrade choice: {choice!r}")
