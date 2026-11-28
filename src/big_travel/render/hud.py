"""HUD: HP, satiety, and inventory slots."""

from __future__ import annotations

import pygame

from big_travel import settings
from big_travel.entities.inventory import Inventory

_HP_FULL = (220, 70, 70)
_SATIETY_FULL = (230, 170, 50)
_EMPTY = (70, 74, 82)
_SLOT_BG = (40, 44, 52)
_SLOT_EDGE = (90, 96, 110)
_SLOT_SELECTED = (230, 210, 90)
_STONE = (140, 140, 150)
_STICK = (140, 90, 40)

_SLOT_SIZE = 14
_SLOT_GAP = 2
_SLOT_MARGIN = 4


def render_hud(
    surface: pygame.Surface,
    hp: int = 3,
    max_hp: int = 3,
    satiety: int = 3,
    max_satiety: int = 3,
    inventory: Inventory | None = None,
) -> None:
    # HP row (red / gray), satiety row below (amber / gray).
    for i in range(max(0, max_hp)):
        color = _HP_FULL if i < hp else _EMPTY
        pygame.draw.rect(surface, color, pygame.Rect(4 + i * 10, 4, 8, 6))
    for i in range(max(0, max_satiety)):
        color = _SATIETY_FULL if i < satiety else _EMPTY
        pygame.draw.rect(surface, color, pygame.Rect(4 + i * 10, 14, 8, 6))

    if inventory is not None:
        _draw_inventory(surface, inventory)


def _draw_inventory(surface: pygame.Surface, inventory: Inventory) -> None:
    count = inventory.slots
    if count <= 0:
        return
    total_w = count * _SLOT_SIZE + (count - 1) * _SLOT_GAP
    x0 = surface.get_width() - _SLOT_MARGIN - total_w
    y0 = surface.get_height() - _SLOT_MARGIN - _SLOT_SIZE

    for index in range(count):
        x = x0 + index * (_SLOT_SIZE + _SLOT_GAP)
        slot = pygame.Rect(x, y0, _SLOT_SIZE, _SLOT_SIZE)
        pygame.draw.rect(surface, _SLOT_BG, slot)
        edge = _SLOT_SELECTED if index == inventory.selected else _SLOT_EDGE
        pygame.draw.rect(surface, edge, slot, 1)
        item_id = inventory.items[index]
        if item_id is not None:
            _draw_inv_icon(surface, item_id, slot)


def _draw_inv_icon(surface: pygame.Surface, item_id: str, slot: pygame.Rect) -> None:
    inner = slot.inflate(-4, -4)
    if item_id == "stone":
        pygame.draw.ellipse(surface, _STONE, inner)
    elif item_id == "stick":
        pygame.draw.line(
            surface,
            _STICK,
            (inner.left + 1, inner.bottom - 2),
            (inner.right - 1, inner.top + 1),
            2,
        )
    else:
        pygame.draw.rect(surface, settings.ACCENT_COLOR, inner)
