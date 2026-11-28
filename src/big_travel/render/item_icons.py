"""Tiny item icons for HUD, world pickups, and craft UI."""

from __future__ import annotations

import pygame

from big_travel import settings

_STONE = (140, 140, 150)
_STONE_EDGE = (90, 90, 100)
_STICK = (140, 90, 40)
_CLUB = (120, 70, 30)
_CLUB_HEAD = (100, 55, 20)
_BAG = (160, 130, 80)
_BAG_EDGE = (110, 85, 50)


def draw_item_icon(
    surface: pygame.Surface,
    item_id: str,
    box: pygame.Rect,
) -> None:
    """Draw a simple icon for ``item_id`` inside ``box``."""
    if item_id == "stone":
        pygame.draw.ellipse(surface, _STONE, box)
        if box.width >= 6 and box.height >= 6:
            pygame.draw.ellipse(surface, _STONE_EDGE, box, 1)
        return

    if item_id == "stick":
        pygame.draw.line(
            surface,
            _STICK,
            (box.left + 1, box.bottom - 2),
            (box.right - 1, box.top + 1),
            max(1, min(2, box.width // 4)),
        )
        return

    if item_id == "club":
        # Shaft + thicker head.
        mid_x = box.centerx
        pygame.draw.line(
            surface,
            _CLUB,
            (mid_x, box.bottom - 1),
            (mid_x, box.centery),
            max(1, min(2, box.width // 5)),
        )
        head = pygame.Rect(0, 0, max(4, box.width - 2), max(3, box.height // 3))
        head.center = (mid_x, box.top + head.height // 2 + 1)
        pygame.draw.ellipse(surface, _CLUB_HEAD, head)
        return

    if item_id == "stone_bag":
        body = box.inflate(-2, -2)
        if body.width < 3 or body.height < 3:
            body = box
        pygame.draw.rect(surface, _BAG, body, border_radius=2)
        pygame.draw.rect(surface, _BAG_EDGE, body, 1, border_radius=2)
        # Drawstring bump.
        bump = pygame.Rect(0, 0, max(2, body.width // 3), max(2, body.height // 4))
        bump.midtop = (body.centerx, body.top - 1)
        pygame.draw.rect(surface, _BAG_EDGE, bump)
        return

    pygame.draw.rect(surface, settings.ACCENT_COLOR, box)
