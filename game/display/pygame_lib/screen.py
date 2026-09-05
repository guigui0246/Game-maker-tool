import pygame
from typing import Callable, cast

from .event_manager import EventManager
from .surface import Surface
from .event import Event
from .cursors import Cursor, CursorTypes


_surface_getter = cast(Callable[[], Surface], pygame.display.get_surface)


class GameWindow:
    def __init__(
        self,
        width: int = 800,
        height: int = 600,
        title: str = "Game"
    ):
        pygame.init()
        pygame.display.init()
        pygame.font.init()

        self.screen = pygame.display.set_mode(
            (width, height)
        )

        pygame.display.set_caption(title)

        self.clock = pygame.time.Clock()
        self.running = False

        self.keyboard_manager = EventManager()

        self.update_callbacks: list[Callable[[float], None]] = []
        self.draw_callbacks: list[Callable[[Surface], None]] = []

        self.mouse_down_callbacks: list[Callable[[int, tuple[int, int]], None]] = []
        self.mouse_up_callbacks: list[Callable[[int, tuple[int, int]], None]] = []
        self.mouse_motion_callbacks: list[
            Callable[[tuple[int, int], tuple[int, int], tuple[bool, bool, bool]], None]
        ] = []
        self.mouse_wheel_callbacks: list[Callable[[int, int, bool], None]] = []

        self.event_filters: list[Callable[[Event], bool]] = []

        self.on_close: Callable[[], bool] | None = None

        self._ignore_next_quit = False
        self._trigger_quit = False
        self.catch_alt_f4 = False

    @property
    def width(self) -> int:
        return self.screen.get_width()

    @property
    def height(self) -> int:
        return self.screen.get_height()

    def add_event_filter(self, callback: Callable[[Event], bool]):
        """
        Called for every event before keyboard/mouse callbacks.
        Return True to consume the event.
        """
        self.event_filters.append(callback)

    def remove_event_filter(self, callback: Callable[[Event], bool]):
        if callback in self.event_filters:
            self.event_filters.remove(callback)

    def add_update(self, callback: Callable[[float], None]):
        """
        Called every frame.
        dt = elapsed time in seconds.
        """
        self.update_callbacks.append(callback)

    def add_draw(self, callback: Callable[[Surface], None]):
        """
        Called every frame after update.
        """
        self.draw_callbacks.append(callback)

    def add_mouse_down(self, callback: Callable[[int, tuple[int, int]], None]):
        """
        Called when a mouse button is pressed.
        Receives (button, (x, y)).
        """
        self.mouse_down_callbacks.append(callback)

    def add_mouse_up(self, callback: Callable[[int, tuple[int, int]], None]):
        """
        Called when a mouse button is released.
        Receives (button, (x, y)).
        """
        self.mouse_up_callbacks.append(callback)

    def add_mouse_motion(
        self,
        callback: Callable[[tuple[int, int], tuple[int, int], tuple[bool, bool, bool]], None]
    ):
        """
        Called when the mouse moves.
        Receives (position, rel, buttons).
        """
        self.mouse_motion_callbacks.append(callback)

    def add_mouse_wheel(self, callback: Callable[[int, int, bool], None]):
        """
        Called when the mouse wheel is scrolled.
        Receives (x, y, flipped).
        """
        self.mouse_wheel_callbacks.append(callback)

    def run(self, fps: int = 60):
        self.running = True

        while self.running:
            dt = self.clock.tick(fps) / 1000

            self.handle_events()

            for callback in self.update_callbacks:
                callback(dt)

            self.screen.fill((30, 30, 30, 0))
            self.screen.set_alpha(0)

            for callback in self.draw_callbacks:
                callback(self.screen)

            pygame.display.flip()

    def close(self):
        self.running = False

    def handle_events(self):
        for event in pygame.event.get():
            if (
                self.catch_alt_f4
                and event.type == pygame.KEYDOWN
                and event.key == pygame.K_F4
                and pygame.key.get_mods() & pygame.KMOD_ALT
            ):
                self._ignore_next_quit = True

            if event.type == pygame.QUIT:
                if self._ignore_next_quit:
                    self._ignore_next_quit = False
                    continue
                self._trigger_quit = True
                continue

            consumed = False
            for event_filter in self.event_filters:
                if event_filter(event):
                    consumed = True
                    break
            if consumed:
                continue

            if event.type == pygame.KEYDOWN:
                self.keyboard_manager.key_down(
                    self.convert_key(event.key)
                )

            elif event.type == pygame.KEYUP:
                self.keyboard_manager.key_up(
                    self.convert_key(event.key)
                )

            elif event.type == pygame.MOUSEBUTTONDOWN:
                for callback in self.mouse_down_callbacks:
                    callback(event.button, event.pos)

            elif event.type == pygame.MOUSEBUTTONUP:
                for callback in self.mouse_up_callbacks:
                    callback(event.button, event.pos)

            elif event.type == pygame.MOUSEMOTION:
                for callback in self.mouse_motion_callbacks:
                    callback(event.pos, event.rel, event.buttons)

            elif event.type == pygame.MOUSEWHEEL:
                for callback in self.mouse_wheel_callbacks:
                    callback(event.x, event.y, getattr(event, "flipped", False))

        if not self._trigger_quit:
            return
        self._trigger_quit = False
        if self._ignore_next_quit:
            self._ignore_next_quit = False
            return
        if self.on_close and not self.on_close():
            return
        self.close()

    @staticmethod
    def convert_key(key: int) -> str:
        name = pygame.key.name(key)

        if "ctrl" in name:
            return "ctrl"

        if "shift" in name:
            return "shift"

        if "alt" in name:
            return "alt"

        return name.lower()

    def set_title(self, title: str):
        pygame.display.set_caption(title)

    def get_size(self) -> tuple[int, int]:
        return self.width, self.height

    def _set_display_mode(self, flags: int = 0):
        current_flags = _surface_getter().get_flags()
        self.screen = pygame.display.set_mode(
            (self.width, self.height), current_flags | flags
        )

    def set_size(self, width: int, height: int):
        flags = _surface_getter().get_flags()
        self.screen = pygame.display.set_mode((width, height), flags)

    def set_fullscreen(self, fullscreen: bool):
        flags = _surface_getter().get_flags()
        if fullscreen:
            flags |= pygame.FULLSCREEN
        else:
            flags &= ~pygame.FULLSCREEN
        self.screen = pygame.display.set_mode((self.width, self.height), flags)

    def set_resizable(self, resizable: bool):
        flags = _surface_getter().get_flags()
        if resizable:
            flags |= pygame.RESIZABLE
        else:
            flags &= ~pygame.RESIZABLE
        self.screen = pygame.display.set_mode((self.width, self.height), flags)

    def set_borderless(self, borderless: bool):
        flags = _surface_getter().get_flags()
        if borderless:
            flags |= pygame.NOFRAME
        else:
            flags &= ~pygame.NOFRAME
        self.screen = pygame.display.set_mode((self.width, self.height), flags)

    def set_scaled(self, scaled: bool):
        flags = _surface_getter().get_flags()
        if scaled:
            flags |= pygame.SCALED
        else:
            flags &= ~pygame.SCALED
        self.screen = pygame.display.set_mode((self.width, self.height), flags)

    def set_visible(self, visible: bool):
        flags = _surface_getter().get_flags()
        if visible:
            flags |= pygame.SHOWN
        else:
            flags |= pygame.HIDDEN
            flags &= ~pygame.SHOWN
        self.screen = pygame.display.set_mode((self.width, self.height), flags)

    def set_icon(self, icon: Surface):
        pygame.display.set_icon(icon)

    def set_cursor(self, cursor: Cursor | CursorTypes):
        if isinstance(cursor, CursorTypes):
            cursor = Cursor(cursor)
        pygame.mouse.set_cursor(cursor)  # type: ignore

    def set_mouse_visible(self, visible: bool):
        pygame.mouse.set_visible(visible)

    def is_displayed(self) -> bool:
        return pygame.display.get_active()

    def is_fullscreen(self) -> bool:
        display = _surface_getter()
        return bool(display.get_flags() & pygame.FULLSCREEN)

    def is_resizable(self) -> bool:
        display = _surface_getter()
        return bool(display.get_flags() & pygame.RESIZABLE)

    def is_borderless(self) -> bool:
        display = _surface_getter()
        return bool(display.get_flags() & pygame.NOFRAME)

    def is_scaled(self) -> bool:
        display = _surface_getter()
        return bool(display.get_flags() & pygame.SCALED)

    def is_visible(self) -> bool:
        display = _surface_getter()
        return bool(display.get_flags() & pygame.SHOWN)

    def is_focused(self) -> bool:
        return pygame.mouse.get_focused()
        # display = _surface_getter()
        # if display is None:
        #     return False
        # return bool(display.get_flags() & pygame.ACTIVEEVENT)

    def set_window_transparency(self, transparent: bool):
        flags = _surface_getter().get_flags()
        if transparent:
            flags |= pygame.SRCALPHA
        else:
            flags &= ~pygame.SRCALPHA
        self.screen = pygame.display.set_mode((self.width, self.height), flags)
