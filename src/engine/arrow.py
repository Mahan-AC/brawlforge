import pygame
class Arrow:
    def __init__(self, image_path, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.arrow = pygame.transform.scale(image_path, (width,height))
        self.facing_right_to_left = False
        self.status = False
        self.change_x = 0

    def draw(self, screen, camera_x=0, camera_y=0):
        arrow = pygame.transform.flip(self.arrow, True, False) if self.facing_right_to_left else self.arrow
        screen.blit(arrow, (self.rect.x - int(camera_x), self.rect.y - int(camera_y)))
