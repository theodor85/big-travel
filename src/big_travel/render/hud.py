"""HUD: HP and satiety pips with empty slots for current max."""

from __future__ import annotations

import pygame

_HP_FULL = (220, 70, 70)
_SATIETY_FULL = (230, 170, 50)
_EMPTY = (70, 74, 82)


def render_hud(
    surface: pygame.Surface,
    hp: int = 3,
    max_hp: int = 3,
    satiety: int = 3,
    max_satiety: int = 3,
) -> None:
    # HP row (red / gray), satiety row below (amber / gray).
    for i in range(max(0, max_hp)):
        color = _HP_FULL if i < hp else _EMPTY
        pygame.draw.rect(surface, color, pygame.Rect(4 + i * 10, 4, 8, 6))
    for i in range(max(0, max_satiety)):
        color = _SATIETY_FULL if i < satiety else _EMPTY
        pygame.draw.rect(surface, color, pygame.Rect(4 + i * 10, 14, 8, 6))
