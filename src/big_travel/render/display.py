"""Stretch internal surface to the window."""

from __future__ import annotations

import pygame


def present(window_surface: pygame.Surface, internal_surface: pygame.Surface) -> None:
    """Scale internal_surface to fill window_surface."""
    pygame.transform.scale(
        internal_surface,
        window_surface.get_size(),
        window_surface,
    )
