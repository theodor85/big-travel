"""Paused overlay: choose where to spend a power point."""

from __future__ import annotations

import pygame

from big_travel import settings

_TITLE = "Очко силы"
_LINES = (
    "1 — Здоровье",
    "2 — Сытость",
    "3 — Прыжок",
    "4 — Инвентарь",
)

_DIM_ALPHA = 140
_TITLE_SIZE = 20
_LINE_SIZE = 14


def _font(size: int) -> pygame.font.Font:
    for name in ("segoeui", "arial", "tahoma", "dejavusans"):
        path = pygame.font.match_font(name)
        if path:
            return pygame.font.Font(path, size)
    return pygame.font.Font(None, size)


def render_upgrade_screen(surface: pygame.Surface) -> None:
    overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, _DIM_ALPHA))
    surface.blit(overlay, (0, 0))

    title = _font(_TITLE_SIZE).render(_TITLE, True, settings.TEXT_COLOR)
    line_font = _font(_LINE_SIZE)
    lines = [line_font.render(text, True, settings.TEXT_COLOR) for text in _LINES]

    cx = surface.get_width() // 2
    cy = surface.get_height() // 2
    surface.blit(title, title.get_rect(center=(cx, cy - 44)))
    for i, line in enumerate(lines):
        surface.blit(line, line.get_rect(center=(cx, cy - 16 + i * 18)))
