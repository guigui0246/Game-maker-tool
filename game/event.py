from typing import Callable


class Event:
    def __init__(self):
        self._on_trigger: list[Callable[[Event], None]] = []
        self._listener_names: dict[str, Callable[[Event], None]] = {}

    def add_listener(self, callback: Callable[[Event], None], name: str | None = None):
        self._on_trigger.append(callback)
        if name:
            self._listener_names[name] = callback

    def remove_listener(self, callback: Callable[[Event], None]):
        self._on_trigger.remove(callback)
        for name, cb in self._listener_names.items():
            if cb == callback:
                del self._listener_names[name]
                return

    def remove_listener_by_name(self, name: str):
        if name in self._listener_names:
            self.remove_listener(self._listener_names[name])

    def get_listener(self, name: str):
        return self._listener_names[name]

    def get_listeners(self) -> list[Callable[[Event], None]]:
        return [self.get_listener(name) for name in self._listener_names]

    def has_listener(self, name: str) -> bool:
        return name in self._listener_names

    def has_listeners(self) -> bool:
        return len(self._on_trigger) > 0

    def clear_listeners(self):
        self._on_trigger.clear()
        self._listener_names.clear()

    def trigger(self):
        for callback in self._on_trigger:
            callback(self)
