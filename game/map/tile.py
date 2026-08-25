from ..saving import Saveable
from ..display import Surface
from ..component_holder import ComponentHolder
from ..display import Image


class Tile(ComponentHolder, Saveable):
    def __init__(self):
        super().__init__(type(self))
        self.image: Image | None = None

    def load_image(self, image_path: str):
        self.image = Image(image_path)
        print(f"Tile image loaded from {image_path}")
        print(self.image.image_path)

    def save_format(self) -> bytes:
        raise NotImplementedError()

    @classmethod
    def load_format(cls, data: bytes) -> "Tile":
        raise NotImplementedError()

    def display(self, view: Surface, position: tuple[int, int]):
        if self.image is None:
            self.image = Image()
        self.image.display(view, position)
