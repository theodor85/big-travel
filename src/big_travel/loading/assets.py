"""Load PNG sprites and tile images. Stub."""

from __future__ import annotations

from pathlib import Path


class AssetLoader:
    """Loads images from assets/. No gameplay logic."""

    def __init__(self, root: Path) -> None:
        self.root = root

    def load_image(self, relative: str):  # -> pygame.Surface later
        raise NotImplementedError(f"load_image({relative!r})")
