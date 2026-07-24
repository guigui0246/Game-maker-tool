from collections import defaultdict
from typing import Set
from .keyboard_event import KeyboardEvent, KeyboardEventType


class KeyboardManager:
    def __init__(self):
        self._pressed: Set[str] = set()
        self._events: dict[tuple[frozenset[str], KeyboardEventType], list[KeyboardEvent]] = defaultdict(list)

    @property
    def pressed(self) -> frozenset[str]:
        return frozenset(self._pressed)

    def is_pressed(self, *keys: str) -> bool:
        """Returns True if ALL keys are currently held."""
        return all(k.lower() in self._pressed for k in keys)

    def combination(self) -> frozenset[str]:
        """Current held combination."""
        return self.pressed

    def register(self, event: KeyboardEvent):
        key = (frozenset(event.keys), event.event_type)
        self._events[key].append(event)

    def unregister(self, event: KeyboardEvent):
        key = (frozenset(event.keys), event.event_type)
        self._events[key].remove(event)
        if not self._events[key]:
            del self._events[key]

    def key_down(self, key: str):
        key = key.lower()

        if key in self._pressed:
            return

        self._pressed.add(key)
        self._dispatch(KeyboardEventType.DOWN, key)

    def key_up(self, key: str):
        key = key.lower()

        self._pressed.discard(key)
        self._dispatch(KeyboardEventType.UP, key)

    def _dispatch(self, event_type: KeyboardEventType, changed_key: str):
        combo = frozenset(self._pressed)

        # Exact combination
        for event in self._events.get((combo, event_type), ()):
            event.trigger()

        # Single key events
        for event in self._events.get((frozenset({changed_key}), event_type), ()):
            event.trigger()
