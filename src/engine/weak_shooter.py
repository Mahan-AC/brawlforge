import pygame
from config import WINDOW_WIDTH
from .enemy_bullet import EnemyBullet
from .enemy import Enemy

class WeakShooter(Enemy):
    def __init__(self, image, x, y, width, height, platforms, target, game, patrol_left=None, patrol_right=None, diff=None):
        super().__init__(image, x, y, width, height, platforms, who="weak", difficulty=diff)
        self.platforms = platforms
        self.direction = 1
        self.target = target
        self.speed = 2
        self.range = WINDOW_WIDTH // 2
        self.shoot_cooldown = 40
        self.shoot_timer = 0
        if diff == "easy":
            self.damage = 2
        elif diff == "normal":
            self.damage = 4
        elif diff == "hard":
            self.damage = 8
        elif diff == "nightmare":
            self.damage = 1000
        else:
            self.damage = 5
        self.game = game
        self.patrol_left = patrol_left if patrol_left is not None else x - 100
        self.patrol_right = patrol_right if patrol_right is not None else x + 100
        self.disguise = None

    def update(self, z="idk"):
        self.disguise = z
        if self.tick_freeze():
            return
        self.patrol()
        if self.shoot_timer > 0:
            self.shoot_timer -= 1

    def patrol(self):
        self.rect.x += self.direction * self.speed

        # Reverse direction at patrol boundaries
        if self.rect.x < self.patrol_left:
            self.rect.x = self.patrol_left
            self.direction = 1
        elif self.rect.x > self.patrol_right:
            self.rect.x = self.patrol_right
            self.direction = -1

        if self.direction == 1:
            self.facing_right_to_left = False
        else:
            self.facing_right_to_left = True

        # Check if still on platform 
        on_platform = False
        for block in self.platforms:
            if block.rect.colliderect(pygame.Rect(self.rect.x, self.rect.y + self.rect.height + 1, self.rect.width, 1)):
                on_platform = True
                break
        if not on_platform:
            self.direction *= -1

        if abs(self.rect.centerx - self.target.rect.centerx) <= self.range and self.shoot_timer <= 0 and self.disguise != "disguise":
            facing_left = self.rect.centerx > self.target.rect.centerx
            bullet = EnemyBullet(
                "weak",
                self.rect.centerx,
                self.rect.centery,
                freeze=False,
                damage=self.damage,
                image=pygame.transform.flip(
                    pygame.transform.scale(self.game.light_img, (30, 30)),
                    True, False
                ) if facing_left else pygame.transform.scale(self.game.light_img, (30, 30)),
                speed=2,
                direction=-7 if facing_left else 7
            )
            self.game.enemy_projectiles.append(bullet)
            self.shoot_timer = self.shoot_cooldown

    def draw(self, screen, cam_x, cam_y):
        if self.facing_right_to_left:
            image = pygame.transform.flip(self.image, True, False)
        else:
            image = self.image
        screen.blit(image, (self.rect.x - cam_x, self.rect.y - cam_y))

        super().draw(screen, cam_x, cam_y)
