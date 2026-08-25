from typing import Callable

import pygame

get_pressed: Callable[[], tuple[bool, ...]] = pygame.key.get_pressed

K_BACKSPACE: int = 8
K_TAB: int = 9
K_RETURN: int = 13
K_ESCAPE: int = 27
K_SPACE: int = 32
K_LEFT: int = 276
K_RIGHT: int = 275
K_UP: int = 273
K_DOWN: int = 274
K_HOME: int = 278
K_END: int = 279
K_DELETE: int = 127
K_INSERT: int = 277
K_PAGEUP: int = 280
K_PAGEDOWN: int = 281
K_LSHIFT: int = 304
K_RSHIFT: int = 303
K_LCTRL: int = 306
K_RCTRL: int = 305
K_LALT: int = 308
K_RALT: int = 307
K_F1: int = 282
K_F2: int = 283
K_F3: int = 284
K_F4: int = 285
K_F5: int = 286
K_F6: int = 287
K_F7: int = 288
K_F8: int = 289
K_F9: int = 290
K_F10: int = 291
K_F11: int = 292
K_F12: int = 293

__all__ = [
    "get_pressed",
    "K_BACKSPACE",
    "K_TAB",
    "K_RETURN",
    "K_ESCAPE",
    "K_SPACE",
    "K_LEFT",
    "K_RIGHT",
    "K_UP",
    "K_DOWN",
    "K_HOME",
    "K_END",
    "K_DELETE",
    "K_INSERT",
    "K_PAGEUP",
    "K_PAGEDOWN",
    "K_LSHIFT",
    "K_RSHIFT",
    "K_LCTRL",
    "K_RCTRL",
    "K_LALT",
    "K_RALT",
    "K_F1",
    "K_F2",
    "K_F3",
    "K_F4",
    "K_F5",
    "K_F6",
    "K_F7",
    "K_F8",
    "K_F9",
    "K_F10",
    "K_F11",
    "K_F12",
]
