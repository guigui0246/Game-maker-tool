from collections.abc import Iterable
from typing import Any, Type, TypeVar, cast

from .components import Component

T = TypeVar("T")


class ComponentHolder:
    def __init__(self, parent: Type[ComponentHolder]) -> None:
        self.parent_dict = set(parent.__dict__.keys())
        self._components: dict[str, Component[Any]] = {}

    def __getitem__(self, key: tuple[str, Type[T]] | str) -> T | Any:
        if isinstance(key, tuple):
            if len(key) != 2:
                raise ValueError("Key must be a tuple of (name, type).")
            t = self._components.get(key[0])
            if t is None:
                raise KeyError(f"Key '{key[0]!r}' not found.")
            if not issubclass(t.get_type(), key[1]):
                raise TypeError(f"Key '{key[0]!r}' is not of type {key[1].__name__}.")
            return cast(T, t.get_data())
        if key not in self._components:
            raise KeyError(f"Key '{key!r}' not found.")
        t = self._components.get(key)
        if t is None:
            raise KeyError(f"Key '{key!r}' not found.")
        return cast(T, t.get_data())

    def __setitem__(self, key: str, value: Any) -> None:
        self._components[key] = Component(value)

    def __delitem__(self, key: str) -> None:
        if key in self._components:
            del self._components[key]

    def __contains__(self, key: str) -> bool:
        return key in self._components

    def __iter__(self):
        return iter(self._components)

    def __len__(self) -> int:
        return len(self._components)

    def __dir__(self) -> Iterable[str]:
        return list(set(list(super().__dir__()) + [
            # Native methods
            '__getitem__',
            '__setitem__',
            '__delitem__',
            '__contains__',
            '__iter__',
            '__len__',
            '__dir__',

            # Module methods
            'add_component',
            'get_component',
            'remove_component',

            # Type methods
            *self.parent_dict
            ] + list(self._components.keys())))

    def add_component(self, name: str, component: Any) -> None:
        self[name] = component

    def get_component(self, name: str) -> Any:
        if name not in self:
            raise KeyError(f"Component '{name!r}' not found.")
        return self[name]

    def remove_component(self, name: str) -> None:
        if name not in self:
            raise KeyError(f"Component '{name!r}' not found.")
        del self[name]
