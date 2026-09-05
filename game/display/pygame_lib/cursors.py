from enum import StrEnum
from typing import Any

import pygame


class CursorTypes(StrEnum):
    SYSTEM_CURSOR_ARROW = "SYSTEM_CURSOR_ARROW"
    SYSTEM_CURSOR_IBEAM = "SYSTEM_CURSOR_IBEAM"
    SYSTEM_CURSOR_WAIT = "SYSTEM_CURSOR_WAIT"
    SYSTEM_CURSOR_CROSSHAIR = "SYSTEM_CURSOR_CROSSHAIR"
    SYSTEM_CURSOR_WAITARROW = "SYSTEM_CURSOR_WAITARROW"
    SYSTEM_CURSOR_SIZENWSE = "SYSTEM_CURSOR_SIZENWSE"
    SYSTEM_CURSOR_SIZENESW = "SYSTEM_CURSOR_SIZENESW"
    SYSTEM_CURSOR_SIZEWE = "SYSTEM_CURSOR_SIZEWE"
    SYSTEM_CURSOR_SIZENS = "SYSTEM_CURSOR_SIZENS"
    SYSTEM_CURSOR_SIZEALL = "SYSTEM_CURSOR_SIZEALL"
    SYSTEM_CURSOR_NO = "SYSTEM_CURSOR_NO"
    SYSTEM_CURSOR_HAND = "SYSTEM_CURSOR_HAND"


class Cursor(pygame.cursors.Cursor):
    def __init__(self, *args: Any) -> None:
        if len(args) == 1 and isinstance(args[0], CursorTypes):
            cursor_type = args[0].value
            valid: list[tuple[int, str]] = list(filter(
                lambda x: x[1] == cursor_type,
                getattr(pygame.cursors, "_cursor_id_table").items()
            ))
            super().__init__(valid[0][0])
        else:
            super().__init__(*args)


__all__ = ["Cursor"]
