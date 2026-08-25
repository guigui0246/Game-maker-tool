from typing import Callable

get_pos: Callable[[], tuple[int, int]]
get_rel: Callable[[], tuple[int, int]]
get_pressed: Callable[[], tuple[bool, bool, bool]]
set_pos: Callable[[tuple[int, int]], None]

BUTTON_LEFT: int
BUTTON_MIDDLE: int
BUTTON_RIGHT: int
BUTTON_WHEEL_UP: int
BUTTON_WHEEL_DOWN: int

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
