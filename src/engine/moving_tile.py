import pygame
from config import TILE_SIZE

class MovingTile:
    def __init__(self, image, x, y, speed, up_limit, down_limit, width_in_tiles=1):
        self.image = image
        self.width_in_tiles = width_in_tiles
        self.rect = pygame.Rect(x, y, TILE_SIZE * width_in_tiles, TILE_SIZE)
        self.speed = speed
        self.up_limit = up_limit
        self.down_limit = down_limit
        self.vertical_speed = speed

    def update(self):
        self.rect.y += self.speed
        if self.rect.y <= self.up_limit or self.rect.y >= self.down_limit:
            self.speed *= -1
        self.vertical_speed = self.speed

    def draw(self, screen, camera_x=0, camera_y=0):
        for i in range(self.width_in_tiles):
            screen.blit(self.image, (self.rect.x + i * TILE_SIZE - camera_x, self.rect.y - camera_y))
