try:
    import pygame  # noqa: F401 # type: ignore
    from .pygame_lib import (
        KeyboardEvent,
        KeyboardEventType,
        EventManager,
        GameWindow,
        Image,
        Surface,
        Button,
        Label,
        Panel,
        TextBox,
        UIManager,
        MouseEvent,
        MouseEventType,
        Event,
        Rect,
        Font,
        font,
        draw,
        Color,
        FRect,
    )
except ImportError:
    raise ImportError("Pygame is not installed. Please install it to use the pygame_lib module.")

# This file can be replaced by any other graphical library,
# as long as it provides the same interface for the classes and functions used in the game.
# The purpose of this file is to provide a unified interface for the game to interact
# with the graphical library, making it easier to switch between different libraries if needed.

__all__ = [
    "KeyboardEvent",
    "KeyboardEventType",
    "EventManager",
    "GameWindow",
    "Image",
    "Surface",
    "Button",
    "Label",
    "Panel",
    "TextBox",
    "UIManager",
    "MouseEvent",
    "MouseEventType",
    "Event",
    "Rect",
    "Font",
    "font",
    "draw",
    "Color",
    "FRect",
]
