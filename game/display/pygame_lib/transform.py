from typing import Callable

from .surface import Surface

scale: Callable[[Surface, tuple[int, int]], Surface] = __import__("pygame").transform.scale
smoothscale: Callable[[Surface, tuple[int, int]], Surface] = __import__("pygame").transform.smoothscale
flip: Callable[[Surface, bool, bool], Surface] = __import__("pygame").transform.flip
rotate: Callable[[Surface, float], Surface] = __import__("pygame").transform.rotate

__all__ = [
    "scale",
    "smoothscale",
    "flip",
    "rotate",
]
