"""Enemy; contact damage applied by combat system. Stub."""

from __future__ import annotations


class Enemy:
    def __init__(
        self,
        enemy_id: str,
        x: float = 0.0,
        y: float = 0.0,
        contact_damage: int = 1,
    ) -> None:
        self.enemy_id = enemy_id
        self.x = x
        self.y = y
        self.contact_damage = contact_damage
