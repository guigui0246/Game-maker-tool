import pygame.font
from typing import Callable, Hashable, Iterable, TypeAlias

Font: TypeAlias = pygame.font.Font
get_default_font: Callable[[], str] = pygame.font.get_default_font
get_fonts: Callable[[], list[str]] = pygame.font.get_fonts
match_font: Callable[
    [str | bytes | Iterable[str | bytes], Hashable, Hashable], str
] = pygame.font.match_font
SysFont: Callable[
    [str | bytes | Iterable[str | bytes] | None, int, Hashable, Hashable], Font
] = pygame.font.SysFont

__all__ = [
    "Font",
    "get_default_font",
    "get_fonts",
    "match_font",
    "SysFont",
]
