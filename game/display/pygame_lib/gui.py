# pyright: reportPrivateUsage=false,reportArgumentType=false

"""Wrapper around pygame_gui providing a backend-agnostic UI toolkit.

The classes exposed here match the interface expected by the rest of the
engine. If the display backend is swapped out later, an equivalent module can
be written and re-exported from :mod:`game.display`.
"""

from __future__ import annotations

from typing import Any, Callable

import pygame
import pygame_gui
from pygame_gui.elements import UIButton, UILabel, UIPanel, UITextEntryLine
from .rect import Rect
from .surface import Surface
from .event import Event


class _UIElement:
    """Base class for wrapped pygame_gui elements."""

    def __init__(self, element: Any):
        self._element = element

    def kill(self) -> None:
        self._element.kill()


class _TextBox(_UIElement):
    """Single-line text entry."""

    def __init__(self, manager: _UIManager, rect: Rect, initial: str = ""):
        self._manager = manager
        self._element: UITextEntryLine = UITextEntryLine(
            relative_rect=rect,
            manager=manager._manager,
            initial_text=initial,
        )
        self._on_submit: Callable[[], None] | None = None

    @property
    def text(self) -> str:
        return self._element.get_text()

    @text.setter
    def text(self, value: str) -> None:
        self._element.set_text(value)

    def focus(self) -> None:
        self._element.focus()

    def is_focused(self) -> bool:
        return bool(self._element.is_focused)

    def on_submit(self, callback: Callable[[], None]) -> None:
        self._on_submit = callback


class TextBox():
    """Public interface for a text box."""
    def __init__(self, manager: UIManager, rect: Rect, initial: str = ""):
        if isinstance(manager, UIManager):  # type: ignore
            self._impl = _TextBox(manager._impl, rect, initial)
        else:
            self._impl = _TextBox(manager, rect, initial)

    @property
    def text(self) -> str:
        return self._impl.text

    @text.setter
    def text(self, value: str) -> None:
        self._impl.text = value

    def focus(self) -> None:
        self._impl.focus()

    def is_focused(self) -> bool:
        return self._impl.is_focused()

    def on_submit(self, callback: Callable[[], None]) -> None:
        self._impl.on_submit(callback)

    def kill(self) -> None:
        self._impl.kill()


class _Button(_UIElement):
    """Clickable button."""

    def __init__(self, manager: _UIManager, rect: pygame.Rect, text: str = ""):
        self._manager = manager
        self._text = text
        self._element: UIButton = UIButton(
            relative_rect=rect,
            text=text,
            manager=manager._manager,
        )

    @property
    def text(self) -> str:
        return self._text

    @text.setter
    def text(self, value: str) -> None:
        self._text = value
        self._element.set_text(value)

    def on_click(self, callback: Callable[[], None]) -> None:
        self._element.bind(pygame_gui.UI_BUTTON_PRESSED, lambda _event: callback())  # type: ignore


class Button():
    """Public interface for a button."""
    def __init__(self, manager: UIManager, rect: Rect, text: str = ""):
        if isinstance(manager, UIManager):  # type: ignore
            self._impl = _Button(manager._impl, rect, text)
        else:
            self._impl = _Button(manager, rect, text)

    @property
    def text(self) -> str:
        return self._impl.text

    @text.setter
    def text(self, value: str) -> None:
        self._impl.text = value

    def on_click(self, callback: Callable[[], None]) -> None:
        self._impl.on_click(callback)

    def kill(self) -> None:
        self._impl.kill()


class _Label(_UIElement):
    """Static text label."""

    def __init__(self, manager: _UIManager, rect: pygame.Rect, text: str = ""):
        self._text = text
        self._element: UILabel = UILabel(
            relative_rect=rect,
            text=text,
            manager=manager._manager,
        )

    @property
    def text(self) -> str:
        return self._text

    @text.setter
    def text(self, value: str) -> None:
        self._text = value
        self._element.set_text(value)


class Label():
    """Public interface for a label."""
    def __init__(self, manager: UIManager, rect: Rect, text: str = ""):
        if isinstance(manager, UIManager):  # type: ignore
            self._impl = _Label(manager._impl, rect, text)
        else:
            self._impl = _Label(manager, rect, text)

    @property
    def text(self) -> str:
        return self._impl.text

    @text.setter
    def text(self, value: str) -> None:
        self._impl.text = value

    def kill(self) -> None:
        self._impl.kill()


class _Panel(_UIElement):
    """Container/panel for grouping elements."""

    def __init__(self, manager: _UIManager, rect: pygame.Rect):
        self._element: UIPanel = UIPanel(
            relative_rect=rect,
            manager=manager._manager,
        )


class Panel():
    """Public interface for a panel."""
    def __init__(self, manager: UIManager, rect: Rect):
        if isinstance(manager, UIManager):  # type: ignore
            self._impl = _Panel(manager._impl, rect)
        else:
            self._impl = _Panel(manager, rect)

    def kill(self) -> None:
        self._impl.kill()


class _UIManager:
    """Wraps pygame_gui.UIManager and plugs into GameWindow.

    Use :meth:`process_event` inside the event loop. It returns ``True`` when
    the UI has consumed the event (e.g. typing in a text box or clicking a
    button), so the caller can skip its own handling.
    """

    def __init__(self, window_size: tuple[int, int], theme_path: str | None = None):
        self._manager = pygame_gui.UIManager(window_size, theme_path)
        self._elements: list[_UIElement] = []

    def process_event(self, event: pygame.event.Event) -> bool:
        """Feed an event to pygame_gui and report whether it was consumed."""
        self._manager.process_events(event)

        if event.type == pygame_gui.UI_TEXT_ENTRY_FINISHED:
            self._dispatch_submit(event.ui_element)
            # Only consume if one of our text boxes handled it; otherwise pass
            # along so other code can use Enter/Return too.
            return self._owns_element(event.ui_element)

        if event.type in (pygame.KEYDOWN, pygame.KEYUP, pygame.TEXTINPUT):
            return self._any_text_focused()

        if event.type in (
            pygame.MOUSEBUTTONDOWN,
            pygame.MOUSEBUTTONUP,
            pygame.MOUSEMOTION,
            pygame.MOUSEWHEEL,
        ):
            return self._mouse_over_ui()

        return False

    def update(self, dt: float) -> None:
        self._manager.update(dt)

    def draw(self, surface: Surface) -> None:
        self._manager.draw_ui(surface)

    def create_text_box(self, rect: Rect, initial: str = "") -> TextBox:
        box = TextBox(self, rect, initial)
        self._elements.append(box)
        return box

    def create_button(self, rect: Rect, text: str = "") -> Button:
        button = Button(self, rect, text)
        self._elements.append(button)
        return button

    def create_label(self, rect: Rect, text: str = "") -> Label:
        label = Label(self, rect, text)
        self._elements.append(label)
        return label

    def create_panel(self, rect: Rect) -> Panel:
        panel = Panel(self, rect)
        self._elements.append(panel)
        return panel

    def _any_text_focused(self) -> bool:
        root = self._manager.get_root_container()
        if root is None:
            return False
        focus_set = root.get_focus_set()
        if focus_set is None:
            return False
        for element in focus_set:
            if isinstance(element, UITextEntryLine) and element.is_focused:
                return True
        return False

    def _mouse_over_ui(self) -> bool:
        root = self._manager.get_root_container()
        if root is None:
            return False
        return bool(getattr(root, "are_contents_hovered", lambda: False)())

    def _dispatch_submit(self, element: pygame_gui.core.UIElement) -> None:
        for wrapper in self._elements:
            if isinstance(wrapper, TextBox):
                wrapper = wrapper._impl
            if isinstance(wrapper, _TextBox) and wrapper._element is element and wrapper._on_submit:
                wrapper._on_submit()

    def _owns_element(self, element: pygame_gui.core.UIElement) -> bool:
        for wrapper in self._elements:
            if wrapper._element is element:
                return True
        return False


class UIManager():
    """Public interface for the UI manager."""
    def __init__(self, window_size: tuple[int, int], theme_path: str | None = None):
        self._impl = _UIManager(window_size, theme_path)

    def process_event(self, event: Event) -> bool:
        return self._impl.process_event(event)

    def update(self, dt: float) -> None:
        self._impl.update(dt)

    def draw(self, surface: Surface) -> None:
        self._impl.draw(surface)

    def create_text_box(self, rect: Rect, initial: str = "") -> TextBox:
        return self._impl.create_text_box(rect, initial)

    def create_button(self, rect: Rect, text: str = "") -> Button:
        return self._impl.create_button(rect, text)

    def create_label(self, rect: Rect, text: str = "") -> Label:
        return self._impl.create_label(rect, text)

    def create_panel(self, rect: Rect) -> Panel:
        return self._impl.create_panel(rect)


__all__ = ["Button", "Label", "Panel", "TextBox", "UIManager"]
