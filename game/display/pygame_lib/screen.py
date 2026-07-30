import pygame
from typing import Callable, cast

from .event_manager import EventManager
from .surface import Surface
from .event import Event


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

        self.width = width
        self.height = height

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

            self.screen.fill((30, 30, 30))

            for callback in self.draw_callbacks:
                callback(cast(Surface, self.screen))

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
                if event_filter(cast(Event, event)):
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
