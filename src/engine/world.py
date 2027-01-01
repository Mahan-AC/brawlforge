import pygame

from config import (
    CAPTION,
    IMAGES_DIR,
    SOUNDS_DIR,
    TILE_SIZE,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
    font_medium,
    init_pygame,
)
from src.utils import load_image, load_music, load_scaled, load_sound

class World:
    def __init__(self):
        init_pygame()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.last_music_state = None

        #sounds
        self.sound_move = load_sound(SOUNDS_DIR / 'walk.wav')
        self.sound_jump = load_sound(SOUNDS_DIR / 'jump.wav')
        self.sound_sword_attack = load_sound(SOUNDS_DIR / 'sword.wav')
        self.sound_arrow = load_sound(SOUNDS_DIR / 'arrow.wav')
        self.sound_explosion = load_sound(SOUNDS_DIR / 'explosion.wav')
        self.sound_fall = load_sound(SOUNDS_DIR / 'fall.wav')
        self.sound_fire_aim = load_sound(SOUNDS_DIR / 'fire_aim.wav')
        self.sound_ice = load_sound(SOUNDS_DIR / 'ice.wav')
        self.sound_meteor = load_sound(SOUNDS_DIR / 'meteor.wav')
        self.sound_ninja = load_sound(SOUNDS_DIR / 'ninja punch.wav')
        self.sound_run = load_sound(SOUNDS_DIR / 'run.wav')
        self.sound_wolf_aim = load_sound(SOUNDS_DIR / 'wolf_aim.mp3')
        self.sound_wolf_attack = load_sound(SOUNDS_DIR / 'wolf_attack.mp3')
        # set volume
        self.sound_move.set_volume(0.5)
        self.sound_jump.set_volume(0.1)
        self.sound_sword_attack.set_volume(0.2)
        self.sound_arrow.set_volume(0.3)
        self.sound_explosion.set_volume(1.0)
        self.sound_fall.set_volume(0.1)
        self.sound_fire_aim.set_volume(0.3)
        self.sound_ice.set_volume(0.3)
        self.sound_meteor.set_volume(1.0)
        self.sound_ninja.set_volume(0.3)
        self.sound_run.set_volume(0.5)
        self.sound_wolf_attack.set_volume(0.5)
        self.sound_wolf_aim.set_volume(0.3)

        #images
        self.tutorial_game = load_image(IMAGES_DIR / 'GAME_IMG' / 'tutorial_game.png').convert_alpha()
        self.difficulty_menu_image = load_image(IMAGES_DIR / 'GAME_IMG' / 'Diff_menu.png').convert_alpha()
        self.box = load_image(IMAGES_DIR / 'GAME_IMG' / 'box.png').convert_alpha()
        self.bh = load_image(IMAGES_DIR / 'GAME_IMG' / 'bh.png').convert_alpha()
        self.boss = load_image(IMAGES_DIR / 'GAME_IMG' / 'Boss Fight.png').convert_alpha()
        self.black_hole_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'black_hole.png').convert_alpha()
        self.win_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'Win.png').convert_alpha()
        self.game_over_image = load_image(IMAGES_DIR / 'GAME_IMG' / 'Game_over.png').convert_alpha()
        self.meteor_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'Meteor.png').convert_alpha()
        self.lava_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'Lava.png').convert_alpha()
        self.arrow_image = load_image(IMAGES_DIR / 'GAME_IMG' / 'arrow.png').convert_alpha()
        self.claw_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'claw.png').convert_alpha()
        self.kunai_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'Kunai.png').convert_alpha()
        self.dart_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'Dart.png').convert_alpha()
        self.spine_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'Spine.png').convert_alpha()
        self.char_fire_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'Charge.png').convert_alpha()
        self.char_fire_2_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'Fire_2.png').convert_alpha()
        self.ice_effect_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'Ice_O.png').convert_alpha()
        self.fire_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'Fire.png').convert_alpha()
        self.light_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'Light.png').convert_alpha()
        self.axe_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'axe.png').convert_alpha()
        self.icon_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'excalibur.png').convert_alpha()
        self.tutorial_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'anime-style-clouds.jpg').convert()
        self.ice_tile_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'ice.png').convert_alpha()
        self.menu_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'Menu.png').convert_alpha()
        self.pause_menu_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'Pause_Menu.png').convert_alpha()
        self.heart_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'heart.png').convert_alpha()
        self.game_mode = load_image(IMAGES_DIR / 'GAME_IMG' / 'GAME_MODE.png').convert_alpha()
        self.loading_screen = load_image(IMAGES_DIR / 'GAME_IMG' / 'Loading_Screen.png').convert_alpha()
        self.character_select_bg = load_image(IMAGES_DIR / 'GAME_IMG' / 'Character_select.png').convert_alpha()
        self.map_selection = load_image(IMAGES_DIR / 'GAME_IMG' / 'Map_Selection.png').convert_alpha()
        self.n_portal = load_image(IMAGES_DIR / 'GAME_IMG' / 'N_Portal.png').convert_alpha()
        self.b_portal = load_image(IMAGES_DIR / 'GAME_IMG' / 'B_Portal.png').convert_alpha()
        self.powerup_images = {
            "health": load_scaled(IMAGES_DIR / 'GAME_IMG' / 'Heart_booster.png'),
            "shield": load_scaled(IMAGES_DIR / 'GAME_IMG' / 'Shield_booster.png'),
            "jump": load_scaled(IMAGES_DIR / 'GAME_IMG' / 'Jump_booster.png'),
            "attack": load_scaled(IMAGES_DIR / 'GAME_IMG' / 'Damage_booster.png'),
            "freeze": load_scaled(IMAGES_DIR / 'GAME_IMG' / 'Frozen_booster.png'),
            "speed": load_scaled(IMAGES_DIR / 'GAME_IMG' / 'Speed_booster.png'),
        }
        # Maps
        self.game_img_1 = load_image(IMAGES_DIR / 'GAME_IMG' / 'GAME_1_BG.png').convert_alpha()
        self.game_img_2 = load_image(IMAGES_DIR / 'GAME_IMG' / 'GAME_2_BG.png').convert_alpha()
        self.game_img_3 = load_image(IMAGES_DIR / 'GAME_IMG' / 'GAME_3_BG.png').convert_alpha()
        self.game_img_4 = load_image(IMAGES_DIR / 'GAME_IMG' / 'GAME_4_BG.png').convert_alpha()
        self.game_img_5 = load_image(IMAGES_DIR / 'GAME_IMG' / 'GAME_5_BG.png').convert_alpha()
        self.game_img_6 = load_image(IMAGES_DIR / 'GAME_IMG' / 'GAME_6_BG.png').convert_alpha()
        self.game_img_7 = load_image(IMAGES_DIR / 'GAME_IMG' / 'GAME_7_BG.png').convert_alpha()
        # Choose Map
        self.map_1_a_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'map_1_a.png').convert_alpha()
        self.map_1_b_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'map_1_b.png').convert_alpha()
        self.map_2_a_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'map_2_a.png').convert_alpha()
        self.map_2_b_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'map_2_b.png').convert_alpha()
        self.map_3_a_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'map_3_a.png').convert_alpha()
        self.map_3_b_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'map_3_b.png').convert_alpha()
        self.map_4_a_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'map_4_a.png').convert_alpha()
        self.map_4_b_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'map_4_b.png').convert_alpha()
        self.map_5_a_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'map_5_a.png').convert_alpha()
        self.map_5_b_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'map_5_b.png').convert_alpha()
        self.map_6_a_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'map_6_a.png').convert_alpha()
        self.map_6_b_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'map_6_b.png').convert_alpha()
        self.map_7_a_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'map_7_a.png').convert_alpha()
        self.map_7_b_img = load_image(IMAGES_DIR / 'GAME_IMG' / 'map_7_b.png').convert_alpha()

        # Characters
        self.char_1_img = load_image(IMAGES_DIR / 'Legends' / 'Char_1.png').convert_alpha()
        self.char_2_img = load_image(IMAGES_DIR / 'Legends' / 'Char_2.png').convert_alpha()
        self.char_3_img = load_image(IMAGES_DIR / 'Legends' / 'Char_3.png').convert_alpha()
        self.char_4_img = load_image(IMAGES_DIR / 'Legends' / 'Char_4.png').convert_alpha()
        self.char_5_img = load_image(IMAGES_DIR / 'Legends' / 'Char_5.png').convert_alpha()
        self.char_6_img = load_image(IMAGES_DIR / 'Legends' / 'Char_6.png').convert_alpha()
        self.char_7_img = load_image(IMAGES_DIR / 'Legends' / 'Char_7.png').convert_alpha()
        self.char_8_img = load_image(IMAGES_DIR / 'Legends' / 'Char_8.png').convert_alpha()
        self.char_9_img = load_image(IMAGES_DIR / 'Legends' / 'Char_9.png').convert_alpha()
        # Enemies
        self.enemy_1_img = load_image(IMAGES_DIR / 'Enemies' / 'Enemy_1.png').convert_alpha()
        self.enemy_2_img = load_image(IMAGES_DIR / 'Enemies' / 'Enemy_2.png').convert_alpha()
        self.enemy_3_img = load_image(IMAGES_DIR / 'Enemies' / 'Enemy_3.png').convert_alpha()
        self.enemy_4_img = load_image(IMAGES_DIR / 'Enemies' / 'Enemy_4.png').convert_alpha()
        self.enemy_5_img = load_image(IMAGES_DIR / 'Enemies' / 'Enemy_5.png').convert_alpha()
        self.enemy_6_img = load_image(IMAGES_DIR / 'Enemies' / 'Enemy_6.png').convert_alpha()
        self.enemy_7_img = load_image(IMAGES_DIR / 'Enemies' / 'Enemy_7.png').convert_alpha()
        self.enemy_8_img = load_image(IMAGES_DIR / 'Enemies' / 'Enemy_8.png').convert_alpha()
        self.enemy_9_img = load_image(IMAGES_DIR / 'Enemies' / 'Enemy_9.png').convert_alpha()
        self.enemy_10_img = load_image(IMAGES_DIR / 'Enemies' / 'Enemy_10.png').convert_alpha()
        self.enemy_11_img = load_image(IMAGES_DIR / 'Enemies' / 'Enemy_11.png').convert_alpha()
        self.enemy_12_img = load_image(IMAGES_DIR / 'Enemies' / 'Enemy_12.png').convert_alpha()
        self.enemy_13_img = load_image(IMAGES_DIR / 'Enemies' / 'Enemy_13.png').convert_alpha()
        self.enemy_14_img = load_image(IMAGES_DIR / 'Enemies' / 'Enemy_14.png').convert_alpha()
        self.ghost = load_image(IMAGES_DIR / 'GAME_IMG' / 'ChasingBOMB.png').convert_alpha()
        self.queen = load_image(IMAGES_DIR / 'GAME_IMG' / 'Freezing.png').convert_alpha()
        self.og = load_image(IMAGES_DIR / 'GAME_IMG' / 'OldMan.png').convert_alpha()

        # Transforms
        self.tutorial_game = pygame.transform.scale(self.tutorial_game, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.win_img = pygame.transform.scale(self.win_img, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.game_over_image = pygame.transform.scale(self.game_over_image, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.box = pygame.transform.scale(self.box, (WINDOW_WIDTH, 300))
        self.n_portal = pygame.transform.scale(self.n_portal, (10+TILE_SIZE*2, 40+TILE_SIZE*2))
        self.n_portal_s = pygame.transform.scale(self.n_portal, (60+TILE_SIZE*2, 40+TILE_SIZE*2))
        self.b_portal = pygame.transform.scale(self.b_portal, (10+TILE_SIZE*2, 40+TILE_SIZE*2))
        self.heart_img = pygame.transform.scale(self.heart_img, (TILE_SIZE, TILE_SIZE))
        self.ice_tile_img = pygame.transform.scale(self.ice_tile_img, (TILE_SIZE+20, TILE_SIZE))
        self.loading_screen = pygame.transform.scale(self.loading_screen, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.pause_menu_img = pygame.transform.scale(self.pause_menu_img, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.menu_img = pygame.transform.scale(self.menu_img, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.tutorial_img = pygame.transform.scale(self.tutorial_img, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.game_mode = pygame.transform.scale(self.game_mode, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.character_select_bg = pygame.transform.scale(self.character_select_bg, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.game_img_1 = pygame.transform.scale(self.game_img_1, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.game_img_2 = pygame.transform.scale(self.game_img_2, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.game_img_3 = pygame.transform.scale(self.game_img_3, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.game_img_4 = pygame.transform.scale(self.game_img_4, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.game_img_5 = pygame.transform.scale(self.game_img_5, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.game_img_6 = pygame.transform.scale(self.game_img_6, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.game_img_7 = pygame.transform.scale(self.game_img_7, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.map_1_a_img = pygame.transform.scale(self.map_1_a_img, (312, 175))
        self.map_1_b_img = pygame.transform.scale(self.map_1_b_img, (312, 175))
        self.map_2_a_img = pygame.transform.scale(self.map_2_a_img, (312, 175))
        self.map_2_b_img = pygame.transform.scale(self.map_2_b_img, (312, 175))
        self.map_3_a_img = pygame.transform.scale(self.map_3_a_img, (312, 175))
        self.map_3_b_img = pygame.transform.scale(self.map_3_b_img, (312, 175))
        self.map_4_a_img = pygame.transform.scale(self.map_4_a_img, (312, 175))
        self.map_4_b_img = pygame.transform.scale(self.map_4_b_img, (312, 175))
        self.map_5_a_img = pygame.transform.scale(self.map_5_a_img, (312, 175))
        self.map_5_b_img = pygame.transform.scale(self.map_5_b_img, (312, 175))
        self.map_6_a_img = pygame.transform.scale(self.map_6_a_img, (312, 175))
        self.map_6_b_img = pygame.transform.scale(self.map_6_b_img, (312, 175))
        self.map_7_a_img = pygame.transform.scale(self.map_7_a_img, (312, 175))
        self.map_7_b_img = pygame.transform.scale(self.map_7_b_img, (312, 175))
        self.difficulty_menu_image = pygame.transform.scale(self.difficulty_menu_image, (WINDOW_WIDTH, WINDOW_HEIGHT))
        # Set Caption and Icon
        pygame.display.set_caption(CAPTION)
        pygame.display.set_icon(self.icon_img)

    def draw(self, state):
        # Clear the screen first
        self.screen.fill((0, 0, 0))

        if state == "menu":
            self.screen.blit(self.menu_img, (0, 0))
        elif state == "settings":
            self.screen.fill((255, 255, 255))
        elif state == "choose_map":
            self.screen.fill((0, 0, 0))
            self.screen.blit(self.map_selection, (110, 450))
            # Draw all map preview images at their respective TextButton positions
            self.screen.blit(self.map_1_a_img, (self.map_1_a.rect.x, self.map_1_a.rect.y))
            self.screen.blit(self.map_1_b_img, (self.map_1_b.rect.x, self.map_1_b.rect.y))
            self.screen.blit(self.map_2_a_img, (self.map_2_a.rect.x, self.map_2_a.rect.y))
            self.screen.blit(self.map_2_b_img, (self.map_2_b.rect.x, self.map_2_b.rect.y))
            self.screen.blit(self.map_3_a_img, (self.map_3_a.rect.x, self.map_3_a.rect.y))
            self.screen.blit(self.map_3_b_img, (self.map_3_b.rect.x, self.map_3_b.rect.y))
            self.screen.blit(self.map_4_a_img, (self.map_4_a.rect.x, self.map_4_a.rect.y))
            self.screen.blit(self.map_4_b_img, (self.map_4_b.rect.x, self.map_4_b.rect.y))
            self.screen.blit(self.map_5_a_img, (self.map_5_a.rect.x, self.map_5_a.rect.y))
            self.screen.blit(self.map_5_b_img, (self.map_5_b.rect.x, self.map_5_b.rect.y))
            self.screen.blit(self.map_6_a_img, (self.map_6_a.rect.x, self.map_6_a.rect.y))
            self.screen.blit(self.map_6_b_img, (self.map_6_b.rect.x, self.map_6_b.rect.y))
            self.screen.blit(self.map_7_a_img, (self.map_7_a.rect.x, self.map_7_a.rect.y))
            self.screen.blit(self.map_7_b_img, (self.map_7_b.rect.x, self.map_7_b.rect.y))
        elif state == "tutorial":
            self.screen.blit(self.tutorial_img, (0, 0))
        elif state == "play":
            self.screen.blit(self.game_mode, (0, 0))
        elif state == "story_mode":
            self.screen.blit(self.character_select_bg, (0, 0))
        elif state == "Diff":
            self.screen.blit(self.difficulty_menu_image, (0, 0))
        elif state == "first_map" or state == "first_map_a" or state == "first_map_b":
            self.screen.blit(self.game_img_1, (0, 0))
        elif state == "second_map" or state == "second_map_a" or state == "second_map_b":
            self.screen.blit(self.game_img_2, (0, 0))
        elif state == "third_map" or state == "third_map_a" or state == "third_map_b":
            self.screen.blit(self.game_img_3, (0, 0))
        elif state == "fourth_map" or state == "fourth_map_a" or state == "fourth_map_b":
            self.screen.blit(self.game_img_4, (0, 0))
        elif state == "fifth_map" or state == "fifth_map_a" or state == "fifth_map_b":
            text = font_medium.render("Press G and look for some treasures", True, (255, 0, 0))
            self.screen.blit(self.game_img_5, (0, 0))
            self.screen.blit(text, (0,0))
        elif state == "tutorial_fifth_map" or state == "tutorial_fifth_map_a" or state == "tutorial_fifth_map_b":
            self.screen.blit(self.game_img_5, (0, 0))
        elif state == "sixth_map" or state == "sixth_map_a" or state == "sixth_map_b":
            self.screen.blit(self.game_img_6, (0, 0))
        elif state == "seventh_map" or state == "seventh_map_a" or state == "seventh_map_b":
            self.screen.blit(self.game_img_7, (0, 0))
        elif state == "resume":
            self.screen.blit(self.pause_menu_img, (0,0))

    def play_music(self, music_path):
        if self.last_music_state != music_path:
            pygame.mixer.music.stop()
            load_music(music_path)
            pygame.mixer.music.play(-1)
            self.last_music_state = music_path
