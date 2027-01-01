import pygame

from config import CHARACTERS_BY_ABILITY, IMAGES_DIR, SOUNDS_DIR, TILE_SIZE
from src.utils import load_image, load_music
from .animation import Animation, Animator, load_sprite_sheet

class Player:
    def __init__(self, image_path, x, y, width, height, who=None, game=None):
        self.image = pygame.transform.scale(image_path, (width, height))
        collision_width = int(width * 0.3)  # narrower
        collision_height = int(height * 0.65)  # shorter
        offset_x = (width - collision_width) // 2
        offset_y = height - collision_height
        self.offset_x = offset_x
        self.offset_y = offset_y
        self.rect = pygame.Rect(x + offset_x, y + offset_y, collision_width, collision_height)
        self.facing_right_to_left = False  # Direction flag
        self.jump_pressed = False  # Jump cooldown
        self.change_x = 0  # Horizontal velocity
        self.change_y = 0  # Vertical velocity
        self.damage = 10
        self.active_powerups = {}
        self.double_jump_enabled = False
        self.game = game
        self.jump_boost = 1.0
        self.is_frozen = False
        self.on_ground = False
        self.run = False
        self.freeze_timer = 0
        self.damage_booster = 1.0
        self.shield_on = False
        self.speed_boost = 1.0
        self.x = who
        self.heart_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'heart.png').convert_alpha()
        self.heart_img = pygame.transform.scale(self.heart_img, (TILE_SIZE, TILE_SIZE))
        self.holder = 0

        self.animator = Animator()
        self.current_animation = "idle"
        if self.x == "archer" or self.x == "samurai" or self.x == "samurai leader":
            if self.x == "archer" or self.x == "samurai leader":
                z = 96
            else:
                z = 128
            idle_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'idle.png', z, z)
            walk_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Walk.png', z, z)
            run_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Run.png', z, z)
            jump_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Jump.png', z, z)
            Dead_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Dead.png', z, z)
            melee_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Attack_1.png', z, z)
            Hurt_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Hurt.png', z, z)
            Fireball_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Fireball.png', z, z)
            self.animator.add("aim", Animation(Fireball_frames, 50))
        elif self.x == "ox":
            idle_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'idle.png', 128, 128)
            walk_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Walk.png', 128, 128)
            jump_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'idle.png', 128, 128)
            Dead_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Dead.png', 128, 128)
            melee_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Attack_1.png', 128, 128)
            Hurt_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Hurt.png', 128, 128)
        else:
            idle_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'idle.png', 128, 128)
            walk_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Walk.png', 128, 128)
            jump_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Jump.png', 128, 128)
            Dead_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Dead.png', 128, 128)
            melee_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Attack_1.png', 128, 128)
            Hurt_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Hurt.png', 128, 128)
            run_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Run.png', 128, 128)

        if self.x == "wizard":
            range_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Flame_jet.png', 128, 128)
            Fireball_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Fireball.png', 128, 128)
            self.animator.add("range", Animation(range_frames, 80))
            self.animator.add("aim", Animation(Fireball_frames, 50))
        elif self.x == "knight":
            defend_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Defend.png', 128, 128)
            run_attack_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Run+Attack.png', 128, 128)
            self.animator.add("defend", Animation(defend_frames, 60))
            self.animator.add("combo", Animation(run_attack_frames, 60))
        elif self.x == "samurai leader":
            disguise_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Disguise.png', 96, 96)
            self.animator.add("disguise", Animation(disguise_frames, 50))
            self.animator.add("aim", Animation(Fireball_frames, 50))
        elif self.x == "werewolf":
            run_attack_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Run+Attack.png', 128, 128)
            self.animator.add("combo", Animation(run_attack_frames, 60))
        elif self.x == "witch":
            Fireball_frames = load_sprite_sheet(IMAGES_DIR / 'Legends' / f"{self.x}" / 'Fireball.png', 128, 128)
            self.animator.add("aim", Animation(Fireball_frames, 50))

        self.animator.add("jump", Animation(jump_frames, 40))
        self.animator.add("idle", Animation(idle_frames, 150))
        self.animator.add("walk", Animation(walk_frames, 50))
        self.animator.add("melee", Animation(melee_frames, 60))
        self.animator.add("dead", Animation(Dead_frames, 200))
        self.animator.add("hurt", Animation(Hurt_frames, 100))
        if self.x != "ox":
            self.animator.add("run", Animation(run_frames, 30))
        elif self.x == "witch":
            self.animator.add("melee", Animation(melee_frames, 20))

        self.jump_pressed = False
        self.attack_pressed = False
        self.range_pressed = False
        self.melee_hit_applied = False
        self.range_hit_applied = False
        self.shoot_pressed = False
        self.hurt = False
        self.aiming = False

        self.animator.play("idle")  # Start with idle animation

        character = CHARACTERS_BY_ABILITY.get(self.x)
        gameplay_stats = character["gameplay_stats"] if character else {}
        self.max_health = gameplay_stats.get("hp", 100)
        self.damage = gameplay_stats.get("damage", 10)

        self.health = self.max_health

    def draw(self, screen, camera_x=0, camera_y=0, two=0):
        frame = self.animator.get_frame()
        if self.facing_right_to_left:
            frame = pygame.transform.flip(frame, True, False)
        frame = pygame.transform.scale(frame, (self.rect.width + self.offset_x * 2, self.rect.height + self.offset_y))
        draw_x = self.rect.x - self.offset_x - int(camera_x)
        draw_y = self.rect.y - self.offset_y - int(camera_y)
        if self.facing_right_to_left and self.x == "knight":
            draw_x -= 40
        screen.blit(frame, (draw_x, draw_y))

        # Draw health bar
        bar_width = self.rect.width + 350
        bar_height = 20
        health_ratio = self.health / self.max_health
        current_width = int(bar_width * health_ratio)
        if two == 0:
            screen.blit(self.heart_img, (3.5,660))
            pygame.draw.rect(screen, (0,0,0), (2.5+TILE_SIZE, 665, bar_width+10+self.holder, bar_height+10))
            pygame.draw.rect(screen, (255,0,0), (6+TILE_SIZE, 670, bar_width+self.holder, bar_height))
            pygame.draw.rect(screen, (0,200,155), (6+TILE_SIZE, 670, current_width, bar_height))
        elif two == 1:
            screen.blit(self.heart_img, (3.5,0))
            pygame.draw.rect(screen, (0,0,0), (2.5+TILE_SIZE, 5, bar_width+10, bar_height+10))
            pygame.draw.rect(screen, (255,0,0), (6+TILE_SIZE, 10, bar_width, bar_height))
            pygame.draw.rect(screen, (0,200,155), (6+TILE_SIZE, 10, current_width, bar_height))
        elif two == 2:
            screen.blit(self.heart_img, (1213,0))
            pygame.draw.rect(screen, (0,0,0), (787+TILE_SIZE, 5, bar_width+10, bar_height+10))
            pygame.draw.rect(screen, (255,0,0), (792+TILE_SIZE, 10, bar_width, bar_height))
            pygame.draw.rect(screen, (0,200,155), (792+TILE_SIZE, 10, current_width, bar_height))

    def collisions(self, arrow, blocks, enemy=None):
        # Enemy collision
        if enemy is not None:
            if self.rect.colliderect(enemy.rect):
                # Land on enemy
                if self.rect.bottom <= enemy.rect.top + 10 and self.change_y >= 0:
                    self.rect.bottom = enemy.rect.top
                    self.change_y = 0
                    self.on_ground = True
                else:
                    # Side collision
                    self.rect.x -= self.change_x
                    self.change_x = 0

    def update_animation_state(self, arrow_status=False, controls=None):
        keys = pygame.key.get_pressed()
        mouse_buttons = pygame.mouse.get_pressed()
        if controls is None:
            ability_pressed = keys[pygame.K_LSHIFT] or mouse_buttons[1]
            jump_pressed = keys[pygame.K_SPACE]
            attack_pressed = keys[pygame.K_f] or mouse_buttons[2]
            aim_pressed = keys[pygame.K_w] or mouse_buttons[0]
        else:
            ability_pressed = controls.get("ability", False)
            jump_pressed = controls.get("jump", False)
            attack_pressed = controls.get("attack", False)
            aim_pressed = controls.get("aim", False)

        if self.current_animation in ["melee", "range", "combo"]:
            anim = self.animator.animations[self.current_animation]
            if anim.index == len(anim.frames) - 1:
                if not self.on_ground and self.change_y < 0:
                    self.animator.play("jump")
                    self.current_animation = "jump"
                elif self.change_x != 0:
                    self.animator.play("walk")
                    self.current_animation = "walk"
                else:
                    self.animator.play("idle")
                    self.current_animation = "idle"
            return
        # Hurting Logic
        if self.current_animation == "hurt":
            anim = self.animator.animations["hurt"]
            if anim.index == len(anim.frames) - 1:
                # Animation finished, go back to movement animation
                if not self.on_ground and self.change_y < 0:
                    self.animator.play("jump")
                    self.current_animation = "jump"
                elif self.change_x != 0:
                    self.animator.play("walk")
                    self.current_animation = "walk"
                else:
                    self.animator.play("idle")
                    self.current_animation = "idle"
                self.hurt = False
            return

        if self.hurt and self.health > 0:
            if self.current_animation != "hurt":
                self.animator.play("hurt")
                self.current_animation = "hurt"
            return

        # Disguise logic
        if self.current_animation == "disguise":
            anim = self.animator.animations["disguise"]
            if ability_pressed:
                if anim.index == len(anim.frames) - 5: # gets stuck on middle frame
                    anim.timer = 0  # Prevent advancing
                else:
                    pass
            else:
                if anim.index < len(anim.frames) - 1:
                    pass  # Animation will continue
                else:
                    self.animator.play("idle")
                    self.current_animation = "idle"
            return

        # aiming logic
        if self.aiming and arrow_status and self.x != "werewolf" and self.x != "ox" and self.x != "knight" and self.x != "crow":
            if self.current_animation != "aim":
                self.animator.play("aim")
                self.current_animation = "aim"
            anim = self.animator.animations["aim"]
            if anim.index == len(anim.frames) - 1:
                # Animation finished, go back to idle or walk or run
                if self.change_x != 0:
                    self.animator.play("walk")
                    self.current_animation = "walk"
                else:
                    self.animator.play("idle")
                    self.current_animation = "idle"
                self.aiming = False
            return

        if not self.run and self.game:
            self.game.sound_run.stop()
            self.game.run_sound_playing  = False

        new_animation = getattr(self, "new_animation", None)
        if not new_animation:
            if self.health <= 0:
                new_animation = "dead"
            elif not self.on_ground and self.change_y < 0:
                new_animation = "jump"
            elif self.change_x != 0 and (self.run == False or self.x == "ox"):
                new_animation = "walk"
            elif self.change_x != 0 and self.run:
                if self.game and not self.game.run_sound_playing:
                    self.game.sound_run.play(-1)
                    self.game.run_sound_playing  = True
                new_animation = "run"
            else:
                if self.game:
                    self.game.run_sound_playing = False
                new_animation = "idle"

            if self.x != "archer" and self.x != "crow" and self.x != "ox" and self.x != "samurai" and self.x != "witch":
                if ability_pressed and not self.range_pressed and self.x == "wizard":
                    new_animation = "range"
                    self.range_pressed = True
                    self.range_hit_applied = False
                    if self.game and not self.game.fire_aim_sound_playing:
                            load_music(SOUNDS_DIR / 'fire_aim.wav')
                            pygame.mixer.music.set_volume(0.5)
                            pygame.mixer.music.play(0, start=1.7)
                elif not ability_pressed and self.x == "wizard":
                    self.range_pressed = False
                elif ability_pressed and self.x == "knight":
                    new_animation = "defend"
                elif ability_pressed and self.x == "samurai leader":
                        new_animation = "disguise"

            if jump_pressed:
                if self.on_ground and not self.jump_pressed:
                    new_animation = "jump"
                self.jump_pressed = True
            else:
                self.jump_pressed = False

            if attack_pressed and not self.attack_pressed:
                if self.run and (self.x == "knight" or self.x == "werewolf") and self.change_x != 0:
                    new_animation = "combo"
                    if self.game and not self.game.wolf_attack_sound_playing and self.x == "werewolf":
                        self.game.sound_wolf_attack.play()
                    elif self.game and not self.game.sword_sound_playing and self.x == "knight":
                        self.game.sound_sword_attack.play()
                else:
                    new_animation = "melee"
                self.attack_pressed = True
                self.melee_hit_applied = False
                if self.game and not self.game.wolf_attack_sound_playing and self.x == "werewolf":
                    self.game.sound_wolf_attack.play()
                elif self.game and not self.game.ninja_punch_sound_playing and (self.x == "samurai" or self.x == "samurai leader" or self.x == "archer" or self.x == "crow"):
                    self.game.sound_ninja.play()
                elif self.game and not self.game.sword_sound_playing:
                    self.game.sound_sword_attack.play()

            elif not attack_pressed:
                self.attack_pressed = False
            # kinda overwrite the self.aiming stuff but kept it intentionally
            if aim_pressed and self.x != "werewolf" and self.x != "ox" and self.x != "knight" and self.x != "crow":
                new_animation = "aim"

        # Only switch animation if changed
        if self.current_animation != "dead":
            if new_animation != self.current_animation:
                self.animator.play(new_animation)
                self.current_animation = new_animation

        # Reset new_animation after using
        self.new_animation = None

    def check_horizontal_collisions(self, blocks):
        for block in blocks:
            if self.rect.colliderect(block.rect):
                if self.change_x > 0:
                    self.rect.right = block.rect.left
                elif self.change_x < 0:
                    self.rect.left = block.rect.right

    def check_vertical_collisions(self, blocks):
        self.on_ground = False  # Reset every frame

        for block in blocks:
            while self.rect.colliderect(block.rect):
                if self.change_y > 0:  # falling
                    self.rect.bottom = block.rect.top
                    self.change_y = 0
                    self.on_ground = True
                    break
                elif self.change_y < 0:  # jumping
                    self.rect.top = block.rect.bottom
                    self.change_y = 0
                    break

    def activate_powerup(self, type_):
        duration = 10000  # in ms
        self.active_powerups[type_] = pygame.time.get_ticks() + duration
        if type_ == "jump":
            self.double_jump_enabled = True
            self.jump_boost = 1.5
        elif type_ == "freeze":
            self.is_frozen = True
        elif type_ == "attack":
            self.damage_booster = 1.5
        elif type_ == "health":
            if self.x == "wizard":
                self.max_health = 100
                self.health = self.max_health
            elif self.x == "witch":
                self.max_health = 100
                self.health = self.max_health
            elif self.x == "knight":
                self.max_health = 100
                self.health = self.max_health
            elif self.x == "ox":
                self.max_health = 200
                self.health = self.max_health
            elif self.x == "archer":
                self.max_health = 100
                self.health = self.max_health
            elif self.x == "samurai":
                self.max_health = 100
                self.health = self.max_health
            elif self.x == "samurai leader":
                self.max_health = 110
                self.health = self.max_health
            elif self.x == "crow":
                self.max_health = 90
                self.health = self.max_health
            elif self.x == "werewolf":
                self.max_health = 60
                self.health = self.max_health
            else:
                self.max_health = 100
                self.health = self.max_health
        elif type_ == "shield":
            self.shield_on = True
        elif type_ == "speed":
            self.speed_boost = 1.5
            self.run = True

    def update_powerups(self):
        now = pygame.time.get_ticks()
        to_remove = []
        for p, end_time in self.active_powerups.items():
            if now > end_time:
                to_remove.append(p)
        for p in to_remove:
            del self.active_powerups[p]
            if p == "jump":
                self.double_jump_enabled = False
                self.jump_boost = 1.0
            elif p == "freeze":
                self.is_frozen = False
            elif p == "attack":
                self.damage_booster = 1.0
            elif p == "shield":
                self.shield_on = False
            elif p == "speed":
                self.speed_boost = 1.0
                self.run = False

    def update_freeze(self):
        if self.is_frozen:
            self.freeze_timer -= 1
            if self.freeze_timer <= 0:
                self.is_frozen = False
