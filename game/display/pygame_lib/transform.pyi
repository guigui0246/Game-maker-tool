from typing import Callable

from .surface import Surface

scale: Callable[[Surface, tuple[int, int]], Surface]
smoothscale: Callable[[Surface, tuple[int, int]], Surface]
flip: Callable[[Surface, bool, bool], Surface]
rotate: Callable[[Surface, float], Surface]

__all__ = [
    "scale",
    "smoothscale",
    "flip",
    "rotate",
]
