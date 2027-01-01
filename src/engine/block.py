import pygame

class Block:
    def __init__(self, image_path, x, y, width, height, is_platform=False):
        collision_width = int(width)  # narrower
        collision_height = int(height * 0.3)  # shorter
        self.rect = pygame.Rect(x, y, collision_width, collision_height)
        self.image = None
        self.is_platform = is_platform
        if image_path is not None:
            self.image = pygame.transform.scale(image_path, (width, height))

    def draw(self, screen, camera_x=0, camera_y=0):
        if self.image is not None:
            screen.blit(self.image, (self.rect.x - int(camera_x), self.rect.y - int(camera_y)))