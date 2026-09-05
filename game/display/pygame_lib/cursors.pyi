from enum import StrEnum
from typing import overload

from ..typing import IntPoint, SequenceLike
from .surface import Surface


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


class Cursor:
    # TODO: Make the Cursor class doc according to the pygame implementation
    @overload
    def __init__(self, cursor_type: int) -> None:
        ...

    @overload
    def __init__(self, cursor_type: Cursor) -> None:
        ...

    @overload
    def __init__(
        self,
        size: IntPoint,
        hotspot: IntPoint,
        xormasks: SequenceLike[int],
        andmasks: SequenceLike[int]
    ) -> None:
        ...

    @overload
    def __init__(
        self,
        hotspot: IntPoint,
        surface: Surface
    ) -> None:
        ...

    @overload
    def __init__(self, cursor_type: CursorTypes) -> None:
        ...
