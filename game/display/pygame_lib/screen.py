import pygame
from typing import Callable, cast

from .keyboard_manager import KeyboardManager
from .surface import Surface


class GameWindow:
    def __init__(
        self,
        width: int = 800,
        height: int = 600,
        title: str = "Game"
    ):
        pygame.init()

        self.width = width
        self.height = height

        self.screen = pygame.display.set_mode(
            (width, height)
        )

        pygame.display.set_caption(title)

        self.clock = pygame.time.Clock()
        self.running = False

        self.keyboard_manager = KeyboardManager()

        self.update_callbacks: list[Callable[[float], None]] = []
        self.draw_callbacks: list[Callable[[Surface], None]] = []

        self.on_close: Callable[[], bool] | None = None

        self._ignore_next_quit = False
        self._trigger_quit = False
        self.catch_alt_f4 = False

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

        pygame.quit()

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

            elif event.type == pygame.KEYDOWN:
                self.keyboard_manager.key_down(
                    self.convert_key(event.key)
                )

            elif event.type == pygame.KEYUP:
                self.keyboard_manager.key_up(
                    self.convert_key(event.key)
                )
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
