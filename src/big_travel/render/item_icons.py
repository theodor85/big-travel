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
_AXE_HANDLE = (140, 90, 40)
_AXE_HEAD = (170, 175, 185)
_AXE_EDGE = (90, 95, 105)
_LOG = (120, 75, 35)
_LOG_EDGE = (80, 48, 22)
_LOG_RING = (160, 110, 55)
_FLAX_EAR = (210, 180, 70)
_FLAX_EAR_EDGE = (150, 120, 40)
_FLAX_STEM = (90, 140, 50)
_THREAD = (230, 220, 190)
_THREAD_EDGE = (170, 155, 120)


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

    if item_id == "axe":
        # Wooden handle + metal head on one side.
        pygame.draw.line(
            surface,
            _AXE_HANDLE,
            (box.left + 2, box.bottom - 2),
            (box.centerx + 1, box.top + 3),
            max(1, min(2, box.width // 5)),
        )
        head = pygame.Rect(
            0,
            0,
            max(4, box.width // 2 + 1),
            max(3, box.height // 3),
        )
        head.topleft = (box.centerx - 1, box.top + 1)
        pygame.draw.rect(surface, _AXE_HEAD, head)
        pygame.draw.rect(surface, _AXE_EDGE, head, 1)
        return

    if item_id == "log":
        body = box.inflate(-1, -3)
        if body.width < 4 or body.height < 3:
            body = box
        pygame.draw.ellipse(surface, _LOG, body)
        pygame.draw.ellipse(surface, _LOG_EDGE, body, 1)
        ring = pygame.Rect(0, 0, max(2, body.width // 4), max(2, body.height - 2))
        ring.midleft = (body.left + 1, body.centery)
        pygame.draw.ellipse(surface, _LOG_RING, ring)
        return

    if item_id == "flax_ear":
        stem = pygame.Rect(box.centerx - 1, box.centery, 2, max(3, box.height // 2))
        pygame.draw.rect(surface, _FLAX_STEM, stem)
        head = pygame.Rect(0, 0, max(4, box.width - 3), max(4, box.height // 2))
        head.midbottom = (box.centerx, box.centery + 1)
        pygame.draw.ellipse(surface, _FLAX_EAR, head)
        pygame.draw.ellipse(surface, _FLAX_EAR_EDGE, head, 1)
        return

    if item_id == "thread":
        pygame.draw.arc(
            surface,
            _THREAD,
            box.inflate(-2, -2),
            0.4,
            5.4,
            max(1, min(2, box.width // 5)),
        )
        pygame.draw.arc(
            surface,
            _THREAD_EDGE,
            box.inflate(-4, -1),
            3.4,
            6.0,
            1,
        )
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
