"""Stretch internal surface to the window."""

from __future__ import annotations

import pygame

from big_travel import settings


def present(window_surface: pygame.Surface, internal_surface: pygame.Surface) -> None:
    """Scale internal_surface to fill window_surface."""
    pygame.transform.scale(
        internal_surface,
        window_surface.get_size(),
        window_surface,
    )


def window_to_internal(
    window_pos: tuple[int, int],
    window_size: tuple[int, int] | None = None,
) -> tuple[float, float]:
    """Map window pixel coordinates onto the 320×240 internal frame."""
    wx, wy = window_size or (settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT)
    if wx <= 0 or wy <= 0:
        return 0.0, 0.0
    return (
        window_pos[0] * settings.INTERNAL_WIDTH / wx,
        window_pos[1] * settings.INTERNAL_HEIGHT / wy,
    )
