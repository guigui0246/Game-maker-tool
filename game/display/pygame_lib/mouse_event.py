from ...event import Event
from enum import StrEnum


class MouseEventType(StrEnum):
    DOWN = "down"
    UP = "up"
    MOVE = "move"
    SCROLL = "scroll"


class MouseEvent(Event):
    def __init__(self, button: int | None, position: tuple[int, int], event_type: MouseEventType):
        super().__init__()
        if button is not None and button < 1:
            raise ValueError("MouseEvent button must be >= 1 or None.")
        if button is None and event_type in (MouseEventType.DOWN, MouseEventType.UP):
            raise ValueError("MouseEvent button cannot be None for DOWN or UP events.")
        self.button = button
        self.position = position
        self.event_type = event_type
