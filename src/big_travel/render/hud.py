"""HUD: HP, satiety, and inventory slots."""

from __future__ import annotations

import pygame

from big_travel import settings
from big_travel.entities.inventory import Inventory
from big_travel.render.item_icons import draw_item_icon

_HP_FULL = (220, 70, 70)
_SATIETY_FULL = (230, 170, 50)
_EMPTY = (70, 74, 82)
_SLOT_BG = (40, 44, 52)
_SLOT_EDGE = (90, 96, 110)
_SLOT_SELECTED = (230, 210, 90)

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
            draw_item_icon(surface, item_id, slot.inflate(-4, -4))
