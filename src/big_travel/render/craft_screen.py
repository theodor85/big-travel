"""Crafting modal: inventory row, 9×9 grid, drag-and-drop, craft button."""

from __future__ import annotations

from enum import Enum, auto

import pygame

from big_travel import settings
from big_travel.entities.inventory import Inventory
from big_travel.loading.recipe_parser import Recipe
from big_travel.render.item_icons import draw_item_icon
from big_travel.systems.crafting import (
    find_matching_recipe,
    return_grid_to_inventory,
    try_craft,
)

_TITLE = "Крафт"
_BTN_CRAFT = "Сделать"
_HINT = "E — закрыть"

_DIM_ALPHA = 140
_PANEL = (32, 36, 48)
_PANEL_BORDER = (70, 80, 100)
_SLOT_BG = (40, 44, 52)
_SLOT_EDGE = (90, 96, 110)
_BTN_BG = (55, 90, 70)
_BTN_EDGE = (110, 170, 120)
_BTN_DISABLED = (50, 54, 62)

_TITLE_SIZE = 16
_BTN_SIZE = 12
_HINT_SIZE = 10

_INV_SLOT = 14
_INV_GAP = 2
_GRID_CELL = 14
_GRID_GAP = 1


class CraftActionKind(Enum):
    NONE = auto()
    CLOSE = auto()
    DROP_LEFTOVERS = auto()


class CraftScreen:
    """UI + temporary craft-grid state while the modal is open."""

    def __init__(self, recipes: list[Recipe]) -> None:
        self.recipes = recipes
        self.open = False
        n = settings.CRAFT_GRID_SIZE * settings.CRAFT_GRID_SIZE
        self.grid: list[str | None] = [None] * n
        self.pending_drops: list[str] = []
        self._drag_item: str | None = None
        self._drag_source: tuple[str, int] | None = None
        self._panel = pygame.Rect(12, 6, settings.INTERNAL_WIDTH - 24, 228)
        self._btn_craft = pygame.Rect(0, 0, 0, 0)
        self._inv_rects: list[pygame.Rect] = []
        self._grid_rects: list[pygame.Rect] = []
        self._layout()

    def _layout(self) -> None:
        size = settings.CRAFT_GRID_SIZE
        grid_w = size * _GRID_CELL + (size - 1) * _GRID_GAP
        grid_h = grid_w
        grid_x = self._panel.centerx - grid_w // 2
        grid_y = 52
        self._grid_rects = []
        for row in range(size):
            for col in range(size):
                x = grid_x + col * (_GRID_CELL + _GRID_GAP)
                y = grid_y + row * (_GRID_CELL + _GRID_GAP)
                self._grid_rects.append(pygame.Rect(x, y, _GRID_CELL, _GRID_CELL))

        self._btn_craft = pygame.Rect(
            self._panel.centerx - 40,
            grid_y + grid_h + 6,
            80,
            16,
        )

    def _rebuild_inv_rects(self, inventory: Inventory) -> None:
        count = inventory.slots
        total_w = count * _INV_SLOT + max(0, count - 1) * _INV_GAP
        x0 = self._panel.centerx - total_w // 2
        y0 = 28
        self._inv_rects = [
            pygame.Rect(x0 + i * (_INV_SLOT + _INV_GAP), y0, _INV_SLOT, _INV_SLOT)
            for i in range(count)
        ]

    def open_craft(self) -> None:
        self.open = True
        self._clear_drag()
        n = settings.CRAFT_GRID_SIZE * settings.CRAFT_GRID_SIZE
        self.grid = [None] * n

    def close_and_return(self, inventory: Inventory) -> list[str]:
        """Close modal; put grid items into inventory. Return leftovers to drop."""
        if self._drag_item is not None and self._drag_source is not None:
            self._place_back(self._drag_source, self._drag_item, inventory)
            self._clear_drag()
        leftovers = return_grid_to_inventory(self.grid, inventory.add)
        self.pending_drops = list(leftovers)
        self.open = False
        return leftovers

    def _clear_drag(self) -> None:
        self._drag_item = None
        self._drag_source = None

    def handle_event(
        self,
        event: pygame.event.Event,
        internal_pos: tuple[float, float] | None,
        inventory: Inventory,
    ) -> CraftActionKind:
        if not self.open:
            return CraftActionKind.NONE

        self._rebuild_inv_rects(inventory)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
            leftovers = self.close_and_return(inventory)
            if leftovers:
                return CraftActionKind.DROP_LEFTOVERS
            return CraftActionKind.CLOSE

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if internal_pos is None:
                return CraftActionKind.NONE
            ix, iy = int(internal_pos[0]), int(internal_pos[1])
            if self._btn_craft.collidepoint(ix, iy):
                try_craft(self.grid, self.recipes)
                return CraftActionKind.NONE
            self._begin_drag(ix, iy, inventory)
            return CraftActionKind.NONE

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._drag_item is None:
                return CraftActionKind.NONE
            if internal_pos is None:
                self._cancel_drag(inventory)
                return CraftActionKind.NONE
            ix, iy = int(internal_pos[0]), int(internal_pos[1])
            self._end_drag(ix, iy, inventory)
            return CraftActionKind.NONE

        return CraftActionKind.NONE

    def _begin_drag(self, ix: int, iy: int, inventory: Inventory) -> None:
        for index, rect in enumerate(self._inv_rects):
            if rect.collidepoint(ix, iy):
                item_id = inventory.get_at(index)
                if item_id is None:
                    return
                inventory.take_at(index)
                self._drag_item = item_id
                self._drag_source = ("inv", index)
                return

        for index, rect in enumerate(self._grid_rects):
            if rect.collidepoint(ix, iy):
                item_id = self.grid[index]
                if item_id is None:
                    return
                self.grid[index] = None
                self._drag_item = item_id
                self._drag_source = ("craft", index)
                return

    def _end_drag(self, ix: int, iy: int, inventory: Inventory) -> None:
        item_id = self._drag_item
        source = self._drag_source
        if item_id is None or source is None:
            self._clear_drag()
            return

        for index, rect in enumerate(self._inv_rects):
            if rect.collidepoint(ix, iy):
                occupied = inventory.get_at(index)
                if occupied is None:
                    inventory.set_at(index, item_id)
                else:
                    # Swap with inventory slot.
                    inventory.set_at(index, item_id)
                    self._place_back(source, occupied, inventory)
                self._clear_drag()
                return

        for index, rect in enumerate(self._grid_rects):
            if rect.collidepoint(ix, iy):
                occupied = self.grid[index]
                if occupied is None:
                    self.grid[index] = item_id
                else:
                    self.grid[index] = item_id
                    self._place_back(source, occupied, inventory)
                self._clear_drag()
                return

        # Dropped outside: put back where it came from.
        self._cancel_drag(inventory)

    def _place_back(
        self,
        source: tuple[str, int],
        item_id: str,
        inventory: Inventory,
    ) -> None:
        kind, index = source
        if kind == "inv":
            inventory.set_at(index, item_id)
        else:
            self.grid[index] = item_id

    def _cancel_drag(self, inventory: Inventory) -> None:
        if self._drag_item is not None and self._drag_source is not None:
            self._place_back(self._drag_source, self._drag_item, inventory)
        self._clear_drag()

    def render(
        self,
        surface: pygame.Surface,
        inventory: Inventory,
        mouse_internal: tuple[float, float] | None,
    ) -> None:
        if not self.open:
            return

        self._rebuild_inv_rects(inventory)

        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, _DIM_ALPHA))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, _PANEL, self._panel)
        pygame.draw.rect(surface, _PANEL_BORDER, self._panel, 1)

        title = _font(_TITLE_SIZE).render(_TITLE, True, settings.TEXT_COLOR)
        surface.blit(title, title.get_rect(midtop=(self._panel.centerx, 8)))

        for index, rect in enumerate(self._inv_rects):
            _draw_slot(surface, rect, inventory.get_at(index))

        for index, rect in enumerate(self._grid_rects):
            _draw_slot(surface, rect, self.grid[index])

        match = find_matching_recipe(self.grid, self.recipes)
        btn_color = _BTN_BG if match is not None else _BTN_DISABLED
        pygame.draw.rect(surface, btn_color, self._btn_craft)
        pygame.draw.rect(surface, _BTN_EDGE, self._btn_craft, 1)
        label = _font(_BTN_SIZE).render(_BTN_CRAFT, True, settings.TEXT_COLOR)
        surface.blit(label, label.get_rect(center=self._btn_craft.center))

        hint = _font(_HINT_SIZE).render(_HINT, True, settings.TEXT_COLOR)
        surface.blit(
            hint,
            hint.get_rect(midbottom=(self._panel.centerx, self._panel.bottom - 4)),
        )

        if self._drag_item is not None and mouse_internal is not None:
            mx, my = int(mouse_internal[0]), int(mouse_internal[1])
            ghost = pygame.Rect(0, 0, _INV_SLOT, _INV_SLOT)
            ghost.center = (mx, my)
            _draw_slot(surface, ghost, self._drag_item)


def _draw_slot(
    surface: pygame.Surface,
    rect: pygame.Rect,
    item_id: str | None,
) -> None:
    pygame.draw.rect(surface, _SLOT_BG, rect)
    pygame.draw.rect(surface, _SLOT_EDGE, rect, 1)
    if item_id is not None:
        draw_item_icon(surface, item_id, rect.inflate(-4, -4))


def _font(size: int) -> pygame.font.Font:
    for name in ("segoeui", "arial", "tahoma", "dejavusans"):
        path = pygame.font.match_font(name)
        if path:
            return pygame.font.Font(path, size)
    return pygame.font.Font(None, size)
