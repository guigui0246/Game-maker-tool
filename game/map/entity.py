from ..component_holder import ComponentHolder


class Position(tuple[int, int]):
    def __new__(cls, x: int, y: int):
        return super().__new__(cls, (x, y))

    @property
    def x(self) -> int:
        return self[0]

    @property
    def y(self) -> int:
        return self[1]


class Entity(ComponentHolder):
    def __init__(self, x: int = 0, y: int = 0):
        super().__init__(type(self))
        self.uuid = id(self)
        self.position: Position = Position(x, y)
