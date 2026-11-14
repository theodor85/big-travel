"""Camera centers on player, clamped to location bounds."""

from __future__ import annotations


class Camera:
    def __init__(self, view_w: int, view_h: int) -> None:
        self.view_w = view_w
        self.view_h = view_h
        self.x = 0.0
        self.y = 0.0

    def follow(self, target_x: float, target_y: float, world_w: int, world_h: int) -> None:
        self.x = target_x - self.view_w / 2
        self.y = target_y - self.view_h / 2

        max_x = max(0.0, float(world_w - self.view_w))
        max_y = max(0.0, float(world_h - self.view_h))
        self.x = min(max(self.x, 0.0), max_x)
        self.y = min(max(self.y, 0.0), max_y)
