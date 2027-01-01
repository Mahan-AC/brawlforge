import pygame

class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x, y, image, type_):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(topleft=(x, y))
        self.type = type_
        self.active = True  # Used to hide it after being collected
