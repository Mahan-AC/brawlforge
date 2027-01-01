import pygame

class Enemy:
    def __init__(self, image_path, x, y, width, height, platforms, who="", difficulty=None):
        self.image = pygame.transform.scale(image_path, (width, height))
        self.rect = pygame.Rect(x, y, width, height)
        self.facing_right_to_left = True
        self.change_x = 0
        self.change_y = 0
        if who == "bomb":
            if difficulty == "easy":
                self.max_health = 15
            elif difficulty == "normal":
                self.max_health = 30
            elif difficulty == "hard":
                self.max_health = 60
            elif difficulty == "nightmare":
                self.max_health = 1
            else:
                self.max_health = 50
        elif who == "weak":
            if difficulty == "easy":
                self.max_health = 25
            elif difficulty == "normal":
                self.max_health = 50
            elif difficulty == "hard":
                self.max_health = 100
            elif difficulty == "nightmare":
                self.max_health = 1
            else:
                self.max_health = 75
        elif who == "dash":
            if difficulty == "easy":
                self.max_health = 35
            elif difficulty == "normal":
                self.max_health = 70
            elif difficulty == "hard":
                self.max_health = 140
            elif difficulty == "nightmare":
                self.max_health = 1
            else:
                self.max_health = 100
        elif who == "freeze":
            if difficulty == "easy":
                self.max_health = 30
            elif difficulty == "normal":
                self.max_health = 60
            elif difficulty == "hard":
                self.max_health = 120
            elif difficulty == "nightmare":
                self.max_health = 1
            else:
                self.max_health = 75
        else:
            self.max_health = 50
        self.health = self.max_health
        self.is_frozen = False
        self.freeze_timer = 0

    def freeze(self, duration=120):
        self.is_frozen = True
        self.freeze_timer = duration

    def tick_freeze(self):
        """Count down a freeze. Returns True while the enemy is frozen (skip this frame)."""
        if not self.is_frozen:
            return False
        self.freeze_timer -= 1
        if self.freeze_timer <= 0:
            self.is_frozen = False
        return True

    def update(self):
        #if self.is_frozen:
        #   self.freeze_timer -= 1
        #    if self.freeze_timer <= 0:
        #        self.is_frozen = False
        #    return  # Don't move/shoot while frozen.
        pass

    def draw(self, screen, camera_x, camera_y, x=False):
        # Adjust position for camera
        adjusted_x = self.rect.x - int(camera_x)
        adjusted_y = self.rect.y - int(camera_y)
        # Draw enemy with direction flip
        if self.facing_right_to_left:
            screen.blit(pygame.transform.flip(self.image, True, False), (adjusted_x, adjusted_y))
        else:
            screen.blit(self.image, (adjusted_x, adjusted_y))

        # Draw health bar
        if x is False:
            bar_width = self.rect.width
            bar_height = 5
            health_ratio = self.health / self.max_health
            current_width = int(bar_width * health_ratio)
            pygame.draw.rect(screen, (255,0,0), (self.rect.x - int(camera_x), self.rect.y - int(camera_y) - 15, bar_width, bar_height))
            pygame.draw.rect(screen, (0,200,155), (self.rect.x - int(camera_x), self.rect.y - int(camera_y) - 15, current_width, bar_height))
