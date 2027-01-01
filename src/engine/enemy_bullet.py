import pygame
import math
from config import WINDOW_HEIGHT,WINDOW_WIDTH

class EnemyBullet():
    def __init__(self, type, x, y, target_pos=None, freeze=False, damage=10, image=None, speed=5, direction=7):
        self.type = type
        self.bullet_type = None
        if self.type == "freezing" and target_pos is not None:
            self.rect = pygame.Rect(x, y, 16, 16)
            self.image = image
            self.damage = damage
            self.freeze = freeze
            self.active = True
            self.bullet_type = "freezing"

            dx = target_pos[0] - x
            dy = target_pos[1] - y
            distance = math.hypot(dx, dy)
            if distance == 0:
                distance = 1
            self.change_x = speed * dx / distance
            self.change_y = speed * dy / distance
        
        elif self.type == "weak":
            self.rect = pygame.Rect(x, y, 16, 16)
            self.image = image
            self.direction = direction
            self.change_x = speed * direction
            self.damage = damage
            self.freeze = freeze
            self.active = True
            self.bullet_type = "casual"

        elif self.type == "flame":
            self.rect = pygame.Rect(x, y, 16, 16)
            self.image = image
            self.direction = direction
            self.direction_y = 1
            self.change_x = speed * direction
            self.change_y = 2 * self.direction_y
            self.damage = damage
            self.freeze = freeze
            self.active = True
            self.bullet_type = "flame"

        elif self.type == "meteor":
            self.rect = pygame.Rect(x, y, 40, 40)
            self.image = image
            self.change_y = speed
            self.change_x = speed//2
            self.damage = damage
            self.freeze = freeze
            self.active = True

        elif self.type == "black hole":
            self.rect = pygame.Rect(x, y, 200, WINDOW_HEIGHT)
            self.image = image
            self.change_x = speed - 3
            self.damage = damage + 4000
            self.freeze = freeze
            self.active = True

    def update(self):
        if self.type == "freezing":
            self.rect.x += self.change_x
            self.rect.y += self.change_y

            if (
                self.rect.x < -100 or self.rect.x > WINDOW_WIDTH * 2 + 200 or
                self.rect.y < -100 or self.rect.y > WINDOW_HEIGHT + 200
            ):
                self.active = False
        
        elif self.type == "weak":
            self.rect.x += self.change_x
            if self.rect.x < 0 or self.rect.x > WINDOW_WIDTH*2 + 200:
                self.active = False

        elif self.type == "flame":
            self.rect.x += self.change_x
            self.rect.y += self.change_y
            if self.rect.x >= WINDOW_WIDTH*2 or self.rect.x <= 0:
                self.image = pygame.transform.flip(self.image, True, False)
                self.direction = -1 * self.direction
                self.change_x = abs(self.change_x) * self.direction // abs(self.direction)
            if self.rect.y <= 0 or self.rect.y >= WINDOW_HEIGHT:
                self.direction_y = -1 * self.direction_y
                self.change_y = 2 * self.direction_y

        elif self.type == "meteor":
            self.rect.y += self.change_y
            self.rect.x += self.change_x
            if self.rect.y <= -10 or self.rect.x < 0 or self.rect.x > WINDOW_WIDTH*2 +200:
                self.active = False

        elif self.type == "black hole":
            self.rect.x += self.change_x
            if self.rect.x < -100 or self.rect.x > WINDOW_WIDTH * 2 + 200:
                self.active = False
