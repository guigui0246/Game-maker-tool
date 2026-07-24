from ..component_holder import ComponentHolder


class Tile(ComponentHolder):
    def __init__(self):
        super().__init__(type(self))
