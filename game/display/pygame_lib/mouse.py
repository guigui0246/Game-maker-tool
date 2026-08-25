from typing import Callable

import pygame

get_pos: Callable[[], tuple[int, int]] = pygame.mouse.get_pos
get_rel: Callable[[], tuple[int, int]] = pygame.mouse.get_rel
get_pressed: Callable[[], tuple[bool, bool, bool]] = pygame.mouse.get_pressed
set_pos: Callable[[tuple[int, int]], None] = pygame.mouse.set_pos

BUTTON_LEFT: int = 1
BUTTON_MIDDLE: int = 2
BUTTON_RIGHT: int = 3
BUTTON_WHEEL_UP: int = 4
BUTTON_WHEEL_DOWN: int = 5

__all__ = [
    "get_pos",
    "get_rel",
    "get_pressed",
    "set_pos",
    "BUTTON_LEFT",
    "BUTTON_MIDDLE",
    "BUTTON_RIGHT",
    "BUTTON_WHEEL_UP",
    "BUTTON_WHEEL_DOWN",
]
