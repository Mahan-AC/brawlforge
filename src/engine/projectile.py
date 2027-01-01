import pygame
from config import WINDOW_HEIGHT, WINDOW_WIDTH

class Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, vx, vy, image, damage=10, freeze=False):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(center=(x, y))
        self.vx = vx
        self.vy = vy
        self.damage = damage
        self.freeze = freeze 
        self.active = True

    def update(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        # Check if projectile is out of bounds
        if (self.rect.right < 0 or self.rect.left > WINDOW_WIDTH or
            self.rect.bottom < 0 or self.rect.top > WINDOW_HEIGHT):
            self.active = False