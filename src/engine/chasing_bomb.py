from .enemy import Enemy
from config import SOUNDS_DIR
from src.utils import load_music
import pygame

class ChasingBomb(Enemy):
    def __init__(self, image_path, x, y, width, height, player, damage=30, diff=None, game=None):
        super().__init__(image_path, x, y, width, height, [], who="bomb", difficulty=diff)
        self.player = player
        self.game = game
        self.speed = 3
        if diff == "easy":
            self.damage = 25
        elif diff == "normal":
            self.damage = 50
        elif diff == "hard":
            self.damage = 100
        elif diff == "nightmare":
            self.damage = 1000
        else:
            self.damage = damage
        self.disguise = None

    def update(self, z="idk"):
        self.disguise = z
        if self.tick_freeze():
            return
        # Move towards player
        if self.disguise != "disguise":
            dx = self.player.rect.centerx - self.rect.centerx
            dy = self.player.rect.centery - self.rect.centery
            dist = max(1, (dx**2 + dy**2) ** 0.5)
            self.rect.x += int(self.speed * dx / dist)
            self.rect.y += int(self.speed * dy / dist)

        # Check collision with player
        if self.rect.colliderect(self.player.rect):
            self.player.health -= self.damage
            self.health = 0  
            if self.game and not self.game.explosion_sound_playing:
                load_music(SOUNDS_DIR / 'explosion.wav')
                pygame.mixer.music.play(0, start=2.0)  # Play from 2 seconds
            
        if self.health <= 0:
            self.rect.x = 10000  # Move off-screen to "destroy" it