"""Paused load-menu overlay: list, load, delete with confirm."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path

import pygame

from big_travel import settings
from big_travel.world.saves import SaveInfo, delete_save, list_saves

_TITLE = "Загрузки"
_BTN_LOAD = "Загрузить"
_BTN_DELETE = "Удалить"
_CONFIRM = "Точно удалить?"
_YES = "Да"
_NO = "Нет"

_DIM_ALPHA = 140
_PANEL = (32, 36, 48)
_PANEL_BORDER = (70, 80, 100)
_ROW_SELECTED = (50, 70, 100)
_ROW_HEIGHT = 16
_VISIBLE_ROWS = 8
_TITLE_SIZE = 18
_ROW_SIZE = 12
_BTN_SIZE = 12


class LoadMenuActionKind(Enum):
    NONE = auto()
    CLOSE = auto()
    LOAD = auto()


@dataclass(frozen=True)
class LoadMenuAction:
    kind: LoadMenuActionKind
    path: Path | None = None


def _font(size: int) -> pygame.font.Font:
    for name in ("segoeui", "arial", "tahoma", "dejavusans"):
        path = pygame.font.match_font(name)
        if path:
            return pygame.font.Font(path, size)
    return pygame.font.Font(None, size)


class LoadMenu:
    """UI state for F3 load screen (no disk format knowledge beyond SaveInfo)."""

    def __init__(self, project_root: Path) -> None:
        self._root = project_root
        self.open = False
        self.saves: list[SaveInfo] = []
        self.selected = 0
        self.scroll = 0
        self.confirm_delete = False
        self._panel = pygame.Rect(20, 18, settings.INTERNAL_WIDTH - 40, 204)
        self._list_rect = pygame.Rect(28, 44, settings.INTERNAL_WIDTH - 56, _VISIBLE_ROWS * _ROW_HEIGHT)
        self._btn_load = pygame.Rect(36, 184, 88, 20)
        self._btn_delete = pygame.Rect(136, 184, 88, 20)
        self._yes_rect = pygame.Rect(0, 0, 0, 0)
        self._no_rect = pygame.Rect(0, 0, 0, 0)

    def open_menu(self) -> None:
        self.open = True
        self.confirm_delete = False
        self._reload()
        self.selected = 0
        self.scroll = 0
        self._ensure_visible()

    def close_menu(self) -> None:
        self.open = False
        self.confirm_delete = False

    def _reload(self) -> None:
        self.saves = list_saves(self._root)
        if self.selected >= len(self.saves):
            self.selected = max(0, len(self.saves) - 1)
        self._ensure_visible()

    def _ensure_visible(self) -> None:
        if not self.saves:
            self.scroll = 0
            return
        if self.selected < self.scroll:
            self.scroll = self.selected
        elif self.selected >= self.scroll + _VISIBLE_ROWS:
            self.scroll = self.selected - _VISIBLE_ROWS + 1
        max_scroll = max(0, len(self.saves) - _VISIBLE_ROWS)
        self.scroll = max(0, min(self.scroll, max_scroll))

    def _row_rect(self, index: int) -> pygame.Rect | None:
        if index < self.scroll or index >= self.scroll + _VISIBLE_ROWS:
            return None
        y = self._list_rect.y + (index - self.scroll) * _ROW_HEIGHT
        return pygame.Rect(self._list_rect.x, y, self._list_rect.width, _ROW_HEIGHT)

    def _update_confirm_rects(self) -> None:
        row = self._row_rect(self.selected)
        if row is None or not self.confirm_delete:
            self._yes_rect = pygame.Rect(0, 0, 0, 0)
            self._no_rect = pygame.Rect(0, 0, 0, 0)
            return
        yes_w, no_w = 28, 32
        self._no_rect = pygame.Rect(row.right - no_w - 4, row.y, no_w, row.height)
        self._yes_rect = pygame.Rect(self._no_rect.x - yes_w - 6, row.y, yes_w, row.height)

    def handle_event(
        self,
        event: pygame.event.Event,
        internal_pos: tuple[float, float] | None,
    ) -> LoadMenuAction:
        if not self.open:
            return LoadMenuAction(LoadMenuActionKind.NONE)

        if event.type == pygame.KEYDOWN:
            return self._on_key(event.key)
        if event.type == pygame.MOUSEWHEEL:
            self._scroll_by(-event.y)
            return LoadMenuAction(LoadMenuActionKind.NONE)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if internal_pos is None:
                return LoadMenuAction(LoadMenuActionKind.NONE)
            return self._on_click(internal_pos)
        return LoadMenuAction(LoadMenuActionKind.NONE)

    def _on_key(self, key: int) -> LoadMenuAction:
        if key == pygame.K_F3:
            self.close_menu()
            return LoadMenuAction(LoadMenuActionKind.CLOSE)

        if self.confirm_delete:
            if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return self._do_delete()
            if key == pygame.K_ESCAPE:
                self.confirm_delete = False
                return LoadMenuAction(LoadMenuActionKind.NONE)
            return LoadMenuAction(LoadMenuActionKind.NONE)

        if key == pygame.K_ESCAPE:
            self.close_menu()
            return LoadMenuAction(LoadMenuActionKind.CLOSE)
        if key == pygame.K_UP:
            self._move_selection(-1)
        elif key == pygame.K_DOWN:
            self._move_selection(1)
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return self._do_load()
        elif key == pygame.K_DELETE:
            if self.saves:
                self.confirm_delete = True
        return LoadMenuAction(LoadMenuActionKind.NONE)

    def _on_click(self, pos: tuple[float, float]) -> LoadMenuAction:
        point = (int(pos[0]), int(pos[1]))
        if self.confirm_delete:
            self._update_confirm_rects()
            if self._yes_rect.collidepoint(point):
                return self._do_delete()
            if self._no_rect.collidepoint(point):
                self.confirm_delete = False
                return LoadMenuAction(LoadMenuActionKind.NONE)
            # Click elsewhere on the panel cancels confirm; outside closes.
            if self._panel.collidepoint(point):
                self.confirm_delete = False
                return LoadMenuAction(LoadMenuActionKind.NONE)
            self.close_menu()
            return LoadMenuAction(LoadMenuActionKind.CLOSE)

        if not self._panel.collidepoint(point):
            self.close_menu()
            return LoadMenuAction(LoadMenuActionKind.CLOSE)

        for index in range(self.scroll, min(len(self.saves), self.scroll + _VISIBLE_ROWS)):
            row = self._row_rect(index)
            if row is not None and row.collidepoint(point):
                self.selected = index
                return LoadMenuAction(LoadMenuActionKind.NONE)

        if self._btn_load.collidepoint(point):
            return self._do_load()
        if self._btn_delete.collidepoint(point):
            if self.saves:
                self.confirm_delete = True
            return LoadMenuAction(LoadMenuActionKind.NONE)

        return LoadMenuAction(LoadMenuActionKind.NONE)

    def _move_selection(self, delta: int) -> None:
        if not self.saves:
            return
        self.selected = max(0, min(len(self.saves) - 1, self.selected + delta))
        self._ensure_visible()

    def _scroll_by(self, delta: int) -> None:
        if not self.saves:
            return
        max_scroll = max(0, len(self.saves) - _VISIBLE_ROWS)
        self.scroll = max(0, min(max_scroll, self.scroll + delta))
        if self.selected < self.scroll:
            self.selected = self.scroll
        elif self.selected >= self.scroll + _VISIBLE_ROWS:
            self.selected = self.scroll + _VISIBLE_ROWS - 1

    def _do_load(self) -> LoadMenuAction:
        if not self.saves:
            return LoadMenuAction(LoadMenuActionKind.NONE)
        path = self.saves[self.selected].path
        self.close_menu()
        return LoadMenuAction(LoadMenuActionKind.LOAD, path=path)

    def _do_delete(self) -> LoadMenuAction:
        if not self.saves:
            self.confirm_delete = False
            return LoadMenuAction(LoadMenuActionKind.NONE)
        path = self.saves[self.selected].path
        delete_save(path)
        self.confirm_delete = False
        self._reload()
        return LoadMenuAction(LoadMenuActionKind.NONE)

    def render(self, surface: pygame.Surface) -> None:
        if not self.open:
            return

        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, _DIM_ALPHA))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, _PANEL, self._panel)
        pygame.draw.rect(surface, _PANEL_BORDER, self._panel, 1)

        title = _font(_TITLE_SIZE).render(_TITLE, True, settings.TEXT_COLOR)
        surface.blit(title, title.get_rect(midtop=(self._panel.centerx, self._panel.y + 4)))

        row_font = _font(_ROW_SIZE)
        for index in range(self.scroll, min(len(self.saves), self.scroll + _VISIBLE_ROWS)):
            row = self._row_rect(index)
            if row is None:
                continue
            if index == self.selected:
                pygame.draw.rect(surface, _ROW_SELECTED, row)
            if self.confirm_delete and index == self.selected:
                self._draw_confirm_row(surface, row, row_font)
            else:
                text = row_font.render(self.saves[index].label, True, settings.TEXT_COLOR)
                surface.blit(text, (row.x + 4, row.y + 1))

        self._draw_button(surface, self._btn_load, _BTN_LOAD, enabled=bool(self.saves))
        self._draw_button(surface, self._btn_delete, _BTN_DELETE, enabled=bool(self.saves))

    def _draw_confirm_row(
        self,
        surface: pygame.Surface,
        row: pygame.Rect,
        font: pygame.font.Font,
    ) -> None:
        self._update_confirm_rects()
        prompt = font.render(_CONFIRM, True, settings.TEXT_COLOR)
        surface.blit(prompt, (row.x + 4, row.y + 1))
        yes = font.render(_YES, True, settings.ACCENT_COLOR)
        no = font.render(_NO, True, settings.TEXT_COLOR)
        surface.blit(yes, yes.get_rect(center=self._yes_rect.center))
        surface.blit(no, no.get_rect(center=self._no_rect.center))

    def _draw_button(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        label: str,
        *,
        enabled: bool,
    ) -> None:
        color = _PANEL_BORDER if enabled else (45, 48, 56)
        pygame.draw.rect(surface, color, rect)
        pygame.draw.rect(surface, settings.TEXT_COLOR if enabled else (120, 120, 130), rect, 1)
        text_color = settings.TEXT_COLOR if enabled else (120, 120, 130)
        text = _font(_BTN_SIZE).render(label, True, text_color)
        surface.blit(text, text.get_rect(center=rect.center))
