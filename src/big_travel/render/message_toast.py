"""Short on-screen messages (save, errors, blocked actions, …)."""

from __future__ import annotations

import pygame

from big_travel import settings

_DEFAULT_TEXT = "Сохранено"
_DURATION = 2.0
_FONT_SIZE = 16
_DIM_ALPHA = 160


def _font(size: int) -> pygame.font.Font:
    for name in ("segoeui", "arial", "tahoma", "dejavusans"):
        path = pygame.font.match_font(name)
        if path:
            return pygame.font.Font(path, size)
    return pygame.font.Font(None, size)


class MessageToast:
    """One short message at a time; new show() replaces the previous."""

    def __init__(self) -> None:
        self._remaining = 0.0
        self._text = _DEFAULT_TEXT

    def show(self, text: str = _DEFAULT_TEXT) -> None:
        self._text = text
        self._remaining = _DURATION

    def update(self, dt: float) -> None:
        if self._remaining > 0.0:
            self._remaining = max(0.0, self._remaining - dt)

    @property
    def visible(self) -> bool:
        return self._remaining > 0.0

    def render(self, surface: pygame.Surface) -> None:
        if not self.visible:
            return
        label = _font(_FONT_SIZE).render(self._text, True, settings.TEXT_COLOR)
        pad_x, pad_y = 8, 4
        box = pygame.Surface(
            (label.get_width() + pad_x * 2, label.get_height() + pad_y * 2),
            pygame.SRCALPHA,
        )
        box.fill((0, 0, 0, _DIM_ALPHA))
        box.blit(label, (pad_x, pad_y))
        x = (surface.get_width() - box.get_width()) // 2
        y = 12
        surface.blit(box, (x, y))


# Old name kept so existing imports keep working.
SaveToast = MessageToast
