from ..saving import Saveable
from ..component_holder import ComponentHolder
from ..display import Image, Surface


class Position(tuple[float, float]):
    def __new__(cls, x: float, y: float):
        return super().__new__(cls, (x, y))

    @property
    def x(self) -> float:
        return self[0]

    @property
    def y(self) -> float:
        return self[1]


class Entity(ComponentHolder, Saveable):
    def __init__(self, x: float = 0, y: float = 0):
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

    def display(self, view: Surface, position: tuple[float, float] | None = None):
        if self.image is None:
            self.image = Image()
        self.image.display(
            view,
            (int(position[0]), int(position[1]))
            if position is not None else
            (int(self.position.x), int(self.position.y))
        )
