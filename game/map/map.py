from ..display import Surface
from ..component_holder import ComponentHolder
from .tile import Tile
from .entity import Entity
from ..saving import Saveable


class Map(ComponentHolder, Saveable):
    _map_list: list[Map] = []

    def __init__(self, name: str = "", width: int = 200, height: int = 100):
        super().__init__(type(self))
        if not name:
            name = f"Map_{len(Map._map_list) + 1}"
        self.name = name
        self.width = width
        self.height = height
        Map._map_list.append(self)
        self.tiles: list[list[list[Tile]]] = [[[] for _ in range(width)] for _ in range(height)]
        self.entities: list[Entity] = []

    @staticmethod
    def get_map_list() -> list["Map"]:
        return Map._map_list

    @staticmethod
    def get_map_by_name(name: str) -> "Map":
        for map_ in Map._map_list:
            if map_.name == name:
                return map_
        raise ValueError(f"Map with name '{name}' not found.")

    def save_format(self) -> bytes:
        raise NotImplementedError()

    @classmethod
    def load_format(cls, data: bytes) -> "Map":
        raise NotImplementedError()

    def display(self, view: "Surface"):
        width_ratio = view.get_width() / (self.width)
        height_ratio = view.get_height() / (self.height)
        for y in range(self.height):
            for x in range(self.width):
                for tile in self.tiles[y][x]:
                    tile.display(view, (int(x * width_ratio), int(y * height_ratio)))
        for entity in self.entities:
            entity.display(view, (int(entity.position.x * width_ratio), int(entity.position.y * height_ratio)))
