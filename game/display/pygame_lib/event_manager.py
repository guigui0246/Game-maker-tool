from collections import defaultdict
from enum import StrEnum
from typing import TYPE_CHECKING, Any, Set, TypeAlias
from .keyboard_event import KeyboardEvent, KeyboardEventType
from .mouse_event import MouseEvent, MouseEventType


Event: TypeAlias = KeyboardEvent | MouseEvent

if TYPE_CHECKING:
    class EventType(StrEnum):
        DOWN = KeyboardEventType.DOWN
        UP = KeyboardEventType.UP
        MOVE = MouseEventType.MOVE
        SCROLL = MouseEventType.SCROLL
else:
    EventType = StrEnum("EventType", {e.name: e.value for e in KeyboardEventType} | {e.name: e.value for e in MouseEventType})


class EventManager:
    def __init__(self):
        self.already_called_pressed: Set[str] = set()
        self.already_called_unpressed: Set[str] = set()
        self._pressed: Set[str] = set()
        self._events: dict[tuple[frozenset[str], EventType], list[Event]] = defaultdict(list)

    @property
    def pressed(self) -> frozenset[str]:
        return frozenset(self._pressed)

    def is_pressed(self, *keys: str) -> bool:
        """Returns True if ALL keys are currently held."""
        return all(k.lower() in self._pressed for k in keys)

    def combination(self) -> frozenset[str]:
        """Current held combination."""
        return self.pressed

    def register(self, event: Event):
        if isinstance(event, KeyboardEvent):
            key = (frozenset(event.keys), EventType(event.event_type))
            self._events[key].append(event)
        if isinstance(event, MouseEvent):
            if event.button is None:
                key: tuple[frozenset[str], EventType] = (frozenset(), EventType(event.event_type))
                self._events[key].append(event)
            else:
                key = (frozenset({"Button" + str(event.button)}), EventType(event.event_type))
                self._events[key].append(event)

    def unregister(self, event: Event):
        if isinstance(event, KeyboardEvent):
            key = (frozenset(event.keys), EventType(event.event_type))
            self._events[key].remove(event)
            if not self._events[key]:
                del self._events[key]
        if isinstance(event, MouseEvent):
            if event.button is None:
                key: tuple[frozenset[str], EventType] = (frozenset(), EventType(event.event_type))
                self._events[key].remove(event)
                if not self._events[key]:
                    del self._events[key]
            else:
                key = (frozenset({"Button" + str(event.button)}), EventType(event.event_type))
                self._events[key].remove(event)
                if not self._events[key]:
                    del self._events[key]

    def key_down(self, key: str):
        key = key.lower()

        if key in self._pressed:
            return

        self._pressed.add(key)
        self._dispatch(EventType.DOWN, key)

    def key_up(self, key: str):
        key = key.lower()

        self._pressed.discard(key)
        self._dispatch(EventType.UP, key)

    def click(self, button: int):
        key = "Button" + str(button)
        self._dispatch(EventType.DOWN, key)

    def click_release(self, button: int):
        key = "Button" + str(button)
        self._dispatch(EventType.UP, key)

    def mouse_move(self, position: tuple[int, int]):
        self._dispatch(EventType.MOVE, "", position)

    def mouse_scroll(self, x: int, y: int, flipped: bool):
        self._dispatch(EventType.SCROLL, "", x, y, flipped)

    def _dispatch(self, event_type: EventType, changed_key: str, *args: Any, **kwargs: Any):
        if changed_key == "":
            for event in self._events.get((frozenset(), event_type), ()):
                event.trigger(*args, **kwargs)
            return

        combo = frozenset(self._pressed)

        # Exact combination
        for event in self._events.get((combo, event_type), ()):
            if event_type == EventType.DOWN and str(combo) in self.already_called_pressed:
                continue
            if event_type == EventType.UP and str(combo) in self.already_called_unpressed:
                continue
            if event_type == EventType.DOWN:
                self.already_called_pressed.add(str(combo))
                self.already_called_unpressed.discard(str(combo))
            if event_type == EventType.UP:
                self.already_called_unpressed.add(str(combo))
                self.already_called_pressed.discard(str(combo))
            event.trigger(*args, **kwargs)

        # Single key events
        for event in self._events.get((frozenset({changed_key}), event_type), ()):
            if event_type == EventType.DOWN and str(frozenset({changed_key})) in self.already_called_pressed:
                continue
            if event_type == EventType.UP and str(frozenset({changed_key})) in self.already_called_unpressed:
                continue
            if event_type == EventType.DOWN:
                self.already_called_pressed.add(str(frozenset({changed_key})))
                self.already_called_unpressed.discard(str(frozenset({changed_key})))
            if event_type == EventType.UP:
                self.already_called_unpressed.add(str(frozenset({changed_key})))
                self.already_called_pressed.discard(str(frozenset({changed_key})))
            event.trigger(*args, **kwargs)
