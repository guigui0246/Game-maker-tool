from .map import Map
from ..display import Surface


class MapEditor:
    def __init__(self):
        self.map: Map | None = None
        self.map_surface: Surface | None = None
        self.editor_menu_surface: Surface | None = None
