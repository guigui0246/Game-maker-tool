from ...event import Event
from enum import StrEnum


class KeyboardEventType(StrEnum):
    DOWN = "down"
    UP = "up"


class KeyboardEvent(Event):
    def __init__(self, key: str, event_type: KeyboardEventType):
        super().__init__()
        self.key = key
        self.event_type = event_type

    @property
    def keys(self):
        return tuple(sorted(k.strip() for k in self.key.split("+")))
