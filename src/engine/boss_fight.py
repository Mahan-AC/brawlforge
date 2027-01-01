import pygame
from config import WINDOW_HEIGHT, WINDOW_WIDTH, font_small
from .enemy_bullet import EnemyBullet
from .enemy import Enemy
import random
import threading
from .ai_handler import fetch_completion

class BossFight(Enemy):
    def __init__(self, image, x, y, width, height, platforms, target, game=None, who=False, d=True, diff=None):
        super().__init__(image, x, y, width, height, platforms)
        self.diff = diff
        self.platforms = platforms
        self.target = target
        self.dashing = False
        self.dash_timer = 0
        self.cooldown_timer = 0
        self.game = game  # Needed for shooting
        self.shoot_timer = 0
        self.freeze_attack_timer = 0
        self.last_phase = None
        self.flame_timer = 0
        self.lava_timer = 0
        self.is_lava_going = False
        self.phase = 1 # 1: normal like dasher 2: rampage 3: runaway portal
        self.taunt_request_active = False
        self.black_hole_spawned = False
        self.shadow = who
        if d:
            self.direction = 1
        else:
            self.direction = -1

        if diff == "easy":
            self.speed = 1
            self.dash_speed = 3
            self.dash_speed_for_phase_2 = self.dash_speed + 2
            self.dash_cooldown = 120*3
            self.damage = 4
            self.shoot_cooldown = 40*3
            self.freeze_cooldown = 120*3
            self.range = 150  # Shooting range
            self.dash_range = 75  # Dash range
            self.flame_cooldown = 360*3
            self.lava_cooldown = 360*3
            self.dash_cooldown_for_phase_2 = 120*3
            self.dash_range_for_phase_2 = 250
            self.max_health = 500
            self.health = self.max_health
            self.patrol_y = 0.3
            self.meteor_cooldown = 60*3
        elif diff == "normal":
            self.speed = 1.5
            self.dash_speed = 4
            self.dash_speed_for_phase_2 = self.dash_speed + 2
            self.dash_cooldown = 120*2  
            self.damage = 8
            self.shoot_cooldown = 40*2
            self.freeze_cooldown = 120*2
            self.range = 250  # Shooting range
            self.dash_range = 150  # Dash range
            self.flame_cooldown = 360*2
            self.lava_cooldown = 360*2
            self.dash_cooldown_for_phase_2 = 120*2
            self.dash_range_for_phase_2 = 350
            self.max_health = 1000
            self.health = self.max_health
            self.patrol_y = 0.3
            self.meteor_cooldown = 60
        elif diff == "hard":
            self.speed = 2
            self.dash_speed = 8
            self.dash_speed_for_phase_2 = self.dash_speed + 2
            self.dash_cooldown = 120  
            self.damage = 10
            self.shoot_cooldown = 40
            self.freeze_cooldown = 120
            self.range = 350  # Shooting range
            self.dash_range = 250  # Dash range
            self.flame_cooldown = 360
            self.lava_cooldown = 360
            self.dash_cooldown_for_phase_2 = 120
            self.dash_range_for_phase_2 = 450
            self.max_health = 1500
            self.health = self.max_health
            self.patrol_y = 0.3
            self.meteor_cooldown = 60
        elif diff == "nightmare":
            self.speed = 2
            self.dash_speed = 8
            self.dash_speed_for_phase_2 = self.dash_speed + 2
            self.dash_cooldown = 120  
            self.damage = 10000
            self.shoot_cooldown = 40
            self.freeze_cooldown = 120
            self.range = 350  # Shooting range
            self.dash_range = 250  # Dash range
            self.flame_cooldown = 360
            self.lava_cooldown = 360
            self.dash_cooldown_for_phase_2 = 120
            self.dash_range_for_phase_2 = 450
            self.max_health = 200
            self.health = self.max_health
            self.patrol_y = 0.3
            self.meteor_cooldown = 60
        else:
            self.speed = 2
            self.dash_speed = 8
            self.dash_speed_for_phase_2 = self.dash_speed + 2
            self.dash_cooldown = 120  
            self.damage = 10
            self.shoot_cooldown = 40
            self.freeze_cooldown = 120
            self.range = 350  # Shooting range
            self.dash_range = 250  # Dash range
            self.flame_cooldown = 360
            self.lava_cooldown = 360
            self.dash_cooldown_for_phase_2 = 120
            self.dash_range_for_phase_2 = 450
            self.max_health = 1000
            self.health = self.max_health
            self.patrol_y = 0.3
            self.meteor_cooldown = 60
 
    def update(self, player="Hero", c_hp=100, m_hp=100):

        previous_phase = self.last_phase
        if self.phase != previous_phase:
            self.boss_taunt(player, c_hp, m_hp)
            self.last_phase = self.phase

        if self.tick_freeze():
            return
        
        self.patrol()

        if self.diff == "easy":
            if self.health > 350:
                self.phase = 1
            elif self.health <= 350 and self.health > 30:
                self.phase = 2
            else:
                self.phase = 3
        elif self.diff == "normal":
            if self.health > 550:
                self.phase = 1
            elif self.health <= 550 and self.health > 30:
                self.phase = 2
            else:
                self.phase = 3
        elif self.diff == "hard":
            if self.health > 1000:
                self.phase = 1
            elif self.health <= 1000 and self.health > 30:
                self.phase = 2
            else:
                self.phase = 3
        elif self.diff == "nightmare":
            if self.health > 130:
                self.phase = 1
            elif self.health <= 130 and self.health > 30:
                self.phase = 2
            else:
                self.phase = 3
        else:
            if self.health > 700:
                self.phase = 1
            elif self.health <= 700 and self.health > 30:
                self.phase = 2
            else:
                self.phase = 3

        if self.phase == 1:
            self.handle_phase_one()
        elif self.phase == 2:
            self.handle_phase_two()
        elif self.phase == 3 and not self.shadow:
            self.handle_phase_three()

    def handle_phase_one(self): # Dashing - straing shooting - freezing shootign
        # Dash if close and on same y-level
        if (abs(self.rect.centerx - self.target.rect.centerx) < self.dash_range and
            abs(self.rect.centery - self.target.rect.centery) < 40 and
            not self.dashing and self.cooldown_timer == 0):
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
        if self.shoot_timer <= 0 and self.game is not None:
            facing_left = self.rect.centerx > self.target.rect.centerx
            bullet = EnemyBullet(
                "weak",
                self.rect.centerx,
                self.rect.centery,
                freeze=False,
                damage=self.damage-3,
                image=pygame.transform.flip(
                    pygame.transform.scale(self.game.light_img, (30, 30)),
                    True, False
                ) if facing_left else pygame.transform.scale(self.game.light_img, (30, 30)),
                direction=-7 if facing_left else 7
            )
            self.game.enemy_projectiles.append(bullet)
            self.shoot_timer = self.shoot_cooldown
        if self.shoot_timer > 0:
            self.shoot_timer -= 1

    def shoot_freezing(self):
        if self.freeze_attack_timer <= 0 and self.game is not None:
            target_pos = self.target.rect.center
            bullet = EnemyBullet(
                "freezing", 
                self.rect.centerx,
                self.rect.centery,
                target_pos,
                image=pygame.transform.scale(self.game.ice_effect_img, (50, 50)),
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
        self.rect.y += self.speed * self.patrol_y # Slight vertical movement 
        # Only clamp to window borders
        if self.rect.left < 20:
            self.rect.left = 20
            self.direction = 1
        elif self.rect.right > WINDOW_WIDTH*2:
            self.rect.right = WINDOW_WIDTH*2
            self.direction = -1
        if self.rect.y < 0 or self.rect.y > 500:
            self.patrol_y = -1 * self.patrol_y
            
        # No platform collision!
        if not self.dashing:
            self.facing_right_to_left = self.direction == -1

    def flame_shooter(self):
        if self.flame_timer <= 0 and self.game is not None:
            facing_left = self.rect.centerx > self.target.rect.centerx
            bullet = EnemyBullet(
                "flame",
                self.rect.centerx,
                self.rect.centery,
                freeze=False,
                damage=self.damage//2,
                image=pygame.transform.flip(
                    pygame.transform.scale(self.game.fire_img, (50, 50)),
                    True, False
                ) if facing_left else pygame.transform.scale(self.game.fire_img, (50, 50)),
                speed=3,
                direction=-5 if facing_left else 5
            )
            self.game.enemy_projectiles.append(bullet)
            self.flame_timer = self.flame_cooldown
        if self.flame_timer > 0:
            self.flame_timer -= 1

    def meteor(self):
        bullet = EnemyBullet(
            "meteor",
            random.randint(0, WINDOW_WIDTH*2),#self.rect.centerx,
            0,#self.rect.centery,
            freeze=False,
            damage=self.damage,
            image=(pygame.transform.scale(self.game.meteor_img, (120, 100))),
            speed= 5,
        )
        self.game.enemy_projectiles.append(bullet)

    def draw_lava(self, screen, camera_x, camera_y):
        self.lava_rects = []  # Always reset at start
        if self.is_lava_going and all(hasattr(self, f"mark_{i}") for i in range(1, 5)):
            lava_y = 260 
            lava_h = 500
            lava_w = 200
            for mark in [self.mark_1, self.mark_2, self.mark_3, self.mark_4]:
                screen.blit(
                    pygame.transform.scale(self.game.lava_img, (lava_w, lava_h)),
                    (int(mark) - camera_x, lava_y - camera_y)
                )
                collision_width = int(lava_w * 0.5)  # narrower
                collision_height = int(lava_h * 0.85)  # shorter
                self.lava_rects.append(pygame.Rect(int(mark), lava_y, collision_width, collision_height))

    def handle_phase_two(self): # three Dashing - lava flame comes from ground - meteor falling - shootable flames
        # Dash if close and on same y-level
        if (abs(self.rect.centerx - self.target.rect.centerx) < self.dash_range_for_phase_2 and
            abs(self.rect.centery - self.target.rect.centery) < 50 and
            not self.dashing and self.cooldown_timer == 0):
            self.dashing = True
            self.dash_timer = 30
            self.direction = 1 if self.target.rect.centerx > self.rect.centerx else -1
            self.facing_right_to_left = self.direction == -1  # Set facing only when dash starts

        if self.dashing:
            self.rect.x += self.dash_speed_for_phase_2 * self.direction
            self.dash_timer -= 1
            if self.dash_timer <= 0:
                self.dashing = False
                self.cooldown_timer = self.dash_cooldown_for_phase_2
        elif self.cooldown_timer > 0:
            self.cooldown_timer -= 1

        #laval/fire comes from ground
        if self.health <= 600:
            if (abs(self.rect.centerx - self.target.rect.centerx) < 600 and
                abs(self.rect.centery - self.target.rect.centery) < 300 and
                not self.is_lava_going and self.cooldown_timer == 0):
                self.is_lava_going = True
                self.lava_timer = 180
                self.mark_1 = - abs(self.target.rect.centerx - self.rect.centerx) + self.rect.centerx
                self.mark_2 = abs(self.target.rect.centerx - self.rect.centerx) + self.rect.centerx
                self.mark_3 = abs(self.target.rect.centerx - self.rect.centerx)//2 + self.rect.centerx
                self.mark_4 = - abs(self.target.rect.centerx - self.rect.centerx)//2 + self.rect.centerx

        
            if self.is_lava_going:
                if self.lava_timer <= 0:
                    self.is_lava_going = False
                    self.cooldown_timer = self.lava_cooldown
                else:
                    self.lava_timer -= 1
            elif self.cooldown_timer > 0:
                self.cooldown_timer -= 1

        #meteor falling
        if self.health <= 450:
            if self.meteor_cooldown <= 0:
                self.meteor()
                self.meteor_cooldown = 120
            else:
                self.meteor_cooldown -= 1       

        #shootable flames
        if self.health <= 300:
            self.flame_shooter()

    def handle_phase_three(self): # black hole eating everything(via scrolling) -> player must survive some seconds by running away from it
        if not self.black_hole_spawned:
            bullet = EnemyBullet(
                "black hole",
                0,
                -300,
                freeze=False,
                damage=2000000,
                image=(pygame.transform.scale(self.game.black_hole_img, (350, WINDOW_HEIGHT*2))),
                speed= 5,
            )
            self.game.enemy_projectiles.append(bullet)
            self.black_hole_spawned = True

    def draw(self, screen, camera_x, camera_y):
        super().draw(screen, camera_x, camera_y, True)
        # Draw boss health bar and name
        bar_width = 700
        bar_height = 10
        if self.shadow == False:
            health_ratio = self.health / self.max_health
            pygame.draw.rect(screen, (0,0,0), (WINDOW_WIDTH//2-bar_width//2-2, 40-2, bar_width+4, bar_height+4))
            pygame.draw.rect(screen, (255,0,0), (WINDOW_WIDTH//2-bar_width//2, 40, bar_width, bar_height))
            pygame.draw.rect(screen, (0,200,155), ((WINDOW_WIDTH//2-bar_width//2), 40, int(bar_width*health_ratio), bar_height))
            name_text = font_small.render("Zar’Vokh the Elemental Tyrant", True, (255,0,0))
            screen.blit(name_text, (WINDOW_WIDTH//2-name_text.get_width()//2, 0))
        else:
            self.health = 1

    def boss_taunt(self, player_name="Hero", current_health=100, max_health=100):
        if self.taunt_request_active:
            return

        prompt = f"""You are a god-like final boss in a dark fantasy game.
        You have three phases, each with a unique taunt style.
        Taunt the player named {player_name}, who has {current_health}/{max_health} HP.
        Be cruel and very brief and short. finish it in 2 3 sentences.
        here is your phase : {self.phase}
        If phase is 1: Mock their name and weakness. Treat them like an insect.
        If phase is 2: Declare yourself a divine savior. Call them unworthy of your attention.
        If phase is 3: Deliver a dark prophecy — their fate is sealed, and they never had a chance, talk about you are about to summon a black hole to kill everybody.
        Note: while taunting don`t mention phases we are, just mock them with just words(no emoji or symbols)."""

        self.taunt_request_active = True
        try:
            threading.Thread(
                target=self._fetch_taunt,
                args=(prompt, self.phase),
                daemon=True,
            ).start()
        except Exception:
            self.taunt_request_active = False
            raise

    def _fetch_taunt(self, prompt, phase):
        try:
            fetch_completion(prompt, phase)
        finally:
            self.taunt_request_active = False
