"""Stationary NPC. Dialogs later. Stub."""

from __future__ import annotations


class Npc:
    def __init__(self, npc_id: str, x: float = 0.0, y: float = 0.0) -> None:
        self.npc_id = npc_id
        self.x = x
        self.y = y
