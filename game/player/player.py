from typing import Any, TypeVar

from game.component_holder import ComponentHolder

from ..components import Component
from .stat import Stat
from .xp import Experience

T = TypeVar("T")


class Player(ComponentHolder):
    _name: str
    _components: dict[str, Component[Any]]

    def __init__(self):
        super().__init__(type(self))
        self._name = ""
        self._components = {}

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str):
        self._name = value

    def add_experience(self, name: str, xp: Experience | None = None) -> None:
        self[name] = xp if xp is not None else Experience()

    def add_stat(self, name: str, stat: Stat | None = None) -> None:
        self[name] = stat if stat is not None else Stat(name)
