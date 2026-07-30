import logging
from typing import cast

import pygame
from .surface import Surface


class Image():
    def __init__(self, image_path: str | None = None):
        self.image_path = image_path
        self.image: Surface | None = None

    def load(self, image_path: str | None = None):
        if image_path is not None:
            self.image_path = image_path
        elif self.image_path is None:
            raise ValueError("No image path provided.")
        self.image = cast(Surface, pygame.image.load(self.image_path))

    def save(self, image_path: str | None = None):
        if image_path is None:
            image_path = self.image_path
        if image_path is None:
            raise ValueError("No image path to save.")
        self.load_safe()
        assert self.image is not None, "Image not loaded and failed to load safely."
        pygame.image.save(cast(pygame.Surface, self.image), image_path)

    def load_safe(self, image_path: str | None = None):
        try:
            self.load(image_path)
        except Exception as e:
            logging.warning(f"Failed to load image from {self.image_path}: {repr(e)}")
            self.image = Surface((100, 100))
            self.image.fill((255, 0, 255))
            self.image.fill((0, 0, 0), ((0, 0), (50, 50)))
            self.image.fill((0, 0, 0), ((50, 50), (100, 100)))

    def display(self, surface: Surface, position: tuple[int, int]):
        if self.image is None:
            self.load_safe()
        assert self.image is not None, "Image not loaded and failed to load safely."
        surface.blit(self.image, position)

    def __reduce__(self):
        return self.__class__, (self.image_path,),
