"""Keyboard intents."""

from __future__ import annotations

from dataclasses import dataclass

import pygame


@dataclass
class ControlState:
    left: bool = False
    right: bool = False
    jump: bool = False
    interact: bool = False


class Controls:
    def poll(self) -> ControlState:
        keys = pygame.key.get_pressed()
        return ControlState(
            left=bool(keys[pygame.K_LEFT] or keys[pygame.K_a]),
            right=bool(keys[pygame.K_RIGHT] or keys[pygame.K_d]),
            jump=bool(keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]),
            interact=bool(keys[pygame.K_e]),
        )
