import pygame
from .enemy_bullet import EnemyBullet
from .enemy import Enemy

class StrongDasher(Enemy):
    def __init__(self, image, x, y, width, height, platforms, target, game=None, diff=None):
        super().__init__(image, x, y, width, height, platforms, who="dash", difficulty=diff)
        self.platforms = platforms
        self.target = target
        self.speed = 2
        self.dash_speed = 8
        self.direction = 1
        self.dashing = False
        self.dash_timer = 0
        self.cooldown_timer = 0
        self.dash_cooldown = 120  
        if diff == "easy":
            self.damage = 2
        elif diff == "normal":
            self.damage = 5
        elif diff == "hard":
            self.damage = 10
        elif diff == "nightmare":
            self.damage = 1000
        else:
            self.damage = 10
        self.game = game  # Needed for shooting
        self.shoot_cooldown = 40
        self.shoot_timer = 0
        self.freeze_cooldown = 120
        self.freeze_attack_timer = 0
        self.range = 350  # Shooting range
        self.dash_range = 150  # Dash range
        self.disguise = None

    def update(self, z="idk"):
        self.disguise = z
        if self.tick_freeze():
            return
        # Dash if close and on same y-level
        if (abs(self.rect.centerx - self.target.rect.centerx) < self.dash_range and
            abs(self.rect.centery - self.target.rect.centery) < 40 and
            not self.dashing and self.cooldown_timer == 0) and self.disguise != "disguise":
            self.dashing = True
            self.dash_timer = 30
            self.direction = 1 if self.target.rect.centerx > self.rect.centerx else -1
            self.facing_right_to_left = self.direction == -1  # Set facing only when dash starts

        if self.dashing:
            self.rect.x += self.dash_speed * self.direction
            self.dash_timer -= 1
            if self.dash_timer <= 0:
                self.dashing = False
                self.cooldown_timer = self.dash_cooldown
        elif self.cooldown_timer > 0:
            self.cooldown_timer -= 1
            self.patrol()
            # While cooling down, shoot like WeakShooter if in range
            if abs(self.rect.centerx - self.target.rect.centerx) <= self.range:
                self.shoot_weak()
        else:
            # If far, shoot freezing shot anywhere
            dist = abs(self.rect.centerx - self.target.rect.centerx)
            if dist > self.range:
                self.shoot_freezing()
            else:
                self.patrol()
                # Also shoot like WeakShooter if in range
                if abs(self.rect.centerx - self.target.rect.centerx) <= self.range:
                    self.shoot_weak()

    def shoot_weak(self):
        if self.shoot_timer <= 0 and self.game is not None and self.disguise != "disguise":
            facing_left = self.rect.centerx > self.target.rect.centerx
            bullet = EnemyBullet(
                "weak",
                self.rect.centerx,
                self.rect.centery-10,
                freeze=False,
                damage=self.damage-3,
                image=pygame.transform.flip(
                    pygame.transform.scale(self.game.axe_img, (50, 50)),
                    True, False
                ) if facing_left else pygame.transform.scale(self.game.axe_img, (50, 50)),
                speed=2,
                direction=-7 if facing_left else 7
            )
            self.game.enemy_projectiles.append(bullet)
            self.shoot_timer = self.shoot_cooldown
        if self.shoot_timer > 0:
            self.shoot_timer -= 1

    def shoot_freezing(self):
        if self.freeze_attack_timer <= 0 and self.game is not None and self.disguise != "disguise":
            target_pos = self.target.rect.center
            bullet = EnemyBullet(
                "freezing", 
                self.rect.centerx,
                self.rect.centery,
                target_pos,
                image=pygame.transform.scale(self.game.ice_effect_img, (30, 30)),
                freeze=True,
                damage=self.damage-2,
                speed=5
            )
            self.game.enemy_projectiles.append(bullet)
            self.freeze_attack_timer = self.freeze_cooldown
        if self.freeze_attack_timer > 0:
            self.freeze_attack_timer -= 1

    def patrol(self):
        self.rect.x += self.direction * self.speed
        on_platform = False
        for block in self.platforms:
            if block.rect.colliderect(pygame.Rect(self.rect.x, self.rect.y + self.rect.height + 1, self.rect.width, 1)):
                on_platform = True
                break
        if not on_platform:
            self.direction *= -1

        # Only update facing if NOT dashing
        if not self.dashing:
            self.facing_right_to_left = self.direction == -1