from ..saving import Saveable
from ..component_holder import ComponentHolder
from ..display import Image, Surface


class Position(tuple[int, int]):
    def __new__(cls, x: int, y: int):
        return super().__new__(cls, (x, y))

    @property
    def x(self) -> int:
        return self[0]

    @property
    def y(self) -> int:
        return self[1]


class Entity(ComponentHolder, Saveable):
    def __init__(self, x: int = 0, y: int = 0):
        super().__init__(type(self))
        self.uuid = id(self)
        self.position: Position = Position(x, y)
        self.image: Image | None = None

    def load_image(self, image_path: str):
        self.image = Image(image_path)

    def save_format(self) -> bytes:
        raise NotImplementedError()

    @classmethod
    def load_format(cls, data: bytes) -> "Entity":
        raise NotImplementedError()

    def display(self, view: Surface, position: tuple[int, int] | None = None):
        if self.image is None:
            self.image = Image()
        self.image.display(view, position if position is not None else (self.position.x, self.position.y))
