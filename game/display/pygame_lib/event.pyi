from typing import TypeAlias

import pygame

Event: TypeAlias = pygame.event.Event

KEYDOWN: int
KEYUP: int
TEXTINPUT: int
MOUSEBUTTONDOWN: int
MOUSEBUTTONUP: int
MOUSEMOTION: int
MOUSEWHEEL: int
QUIT: int

__all__ = [
    "Event",
    "KEYDOWN",
    "KEYUP",
    "TEXTINPUT",
    "MOUSEBUTTONDOWN",
    "MOUSEBUTTONUP",
    "MOUSEMOTION",
    "MOUSEWHEEL",
    "QUIT",
]
