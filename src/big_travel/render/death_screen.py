"""Death overlay: slight dim + short Russian prompt."""

from __future__ import annotations

import pygame

from big_travel import settings

_TITLE = "Вы погибли"
_HINT = "Для продолжения нажмите Enter"

# Soft dim so the world stays visible underneath.
_DIM_ALPHA = 120
_TITLE_SIZE = 22
_HINT_SIZE = 12


def _font(size: int) -> pygame.font.Font:
    # SysFont picks a face with Cyrillic on Windows; default bitmap font does not.
    for name in ("segoeui", "arial", "tahoma", "dejavusans"):
        path = pygame.font.match_font(name)
        if path:
            return pygame.font.Font(path, size)
    return pygame.font.Font(None, size)


def render_death_screen(surface: pygame.Surface) -> None:
    overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, _DIM_ALPHA))
    surface.blit(overlay, (0, 0))

    title = _font(_TITLE_SIZE).render(_TITLE, True, settings.TEXT_COLOR)
    hint = _font(_HINT_SIZE).render(_HINT, True, settings.TEXT_COLOR)

    cx = surface.get_width() // 2
    cy = surface.get_height() // 2
    surface.blit(title, title.get_rect(center=(cx, cy - 10)))
    surface.blit(hint, hint.get_rect(center=(cx, cy + 16)))
