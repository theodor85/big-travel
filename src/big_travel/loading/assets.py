"""Load PNG sprites and tile images from assets/."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame


@dataclass(frozen=True)
class PlayerSprites:
    """Idle pose plus an ordered walk-cycle list (any length >= 1)."""

    idle: pygame.Surface
    walk: tuple[pygame.Surface, ...]


class AssetLoader:
    """Loads images from assets/. No gameplay logic."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self._cache: dict[str, pygame.Surface] = {}

    def load_image(self, relative: str) -> pygame.Surface:
        """Load a PNG/JPG relative to assets root; cache by path."""
        key = relative.replace("\\", "/")
        cached = self._cache.get(key)
        if cached is not None:
            return cached

        path = self.root / key
        if not path.is_file():
            raise FileNotFoundError(f"asset not found: {path}")

        image = pygame.image.load(str(path)).convert_alpha()
        self._cache[key] = image
        return image

    def load_player_frames(self) -> PlayerSprites:
        """Idle + walk_00.png, walk_01.png, … (as many as exist)."""
        idle = self.load_image("sprites/player/idle.png")
        walk: list[pygame.Surface] = []
        index = 0
        while True:
            relative = f"sprites/player/walk_{index:02d}.png"
            path = self.root / relative
            if not path.is_file():
                break
            walk.append(self.load_image(relative))
            index += 1
        if not walk:
            raise FileNotFoundError(
                "no walk frames found (expected sprites/player/walk_00.png …)"
            )
        return PlayerSprites(idle=idle, walk=tuple(walk))
