import pygame
import random
import csv
import time
from pathlib import Path

from .ai_handler import OPENAI_REPLY_EVENT
from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS,
    TILE_TYPES, TILE_TYPES_2, TILE_TYPES_3, TILE_TYPES_4,
    TILE_TYPES_5, TILE_TYPES_6, TILE_TYPES_7, TILE_SIZE,
    CHARACTERS, CHARACTERS_BY_ABILITY,
    IMAGES_DIR, MAPS_DIR, SOUNDS_DIR,
    font_large, font_medium, font_small,
    BLACK, GRAY, TEXT_COLOR, WHITE
)
from src.utils import load_image, load_music
from .world import World
from .player import Player
from .boss_fight import BossFight
from .weak_shooter import WeakShooter
from .freezing_shooter import FreezingShooter
from .strong_dasher import StrongDasher
from .chasing_bomb import ChasingBomb
from .arrow import Arrow
from .block import Block
from .powerup import PowerUp
from .text_button import TextButton
from .moving_tile import MovingTile
from .boss_waves import BOSS_WAVES, DEFAULT_BOSS_WAVES
from .map_data import MAPS, MAPS_BY_ID, MAPS_BY_STATE

MAP_STATES = (
    "first_map", "second_map", "third_map", "fourth_map",
    "fifth_map", "sixth_map", "seventh_map",
)
TAUNT_DISPLAY_MS = 10000


class Game(World):
    def __init__(self):
        super().__init__()
        self.show_loading_screen() # Loading screen
        self.character_selection_cards = self._build_character_selection_cards()
        self.clock = pygame.time.Clock()
        self.state = "menu"  # menu/play/settings/tutorial
        self.boss_taunt_text = None
        self.boss_taunt_timer = 0
        self.settings_guide_font = pygame.font.SysFont("arial", 24)
        self.powerups = pygame.sprite.Group()
        self.selected_character = None
        self.selected_character2 = None
        self.selected_character3 = None
        self.gravity = 0.35
        self.tutorial_character_selected = False
        self.tutorial_map_selection = False
        self.map_ready = False
        self.tutorial_phase = 0
        self.building_map = True
        self.paused_from = None
        self.moving_tile = None
        self.static_map_surface = None
        self.map_blocks = []  # Reset map blocks for the new map
        self.tile_surfaces = []  # Pre-rendered tiles
        self.tile_image_cache = {}
        self.char_for_specific_ability = None
        self.char_for_specific_ability1 = None
        self.char_for_specific_ability2 = None
        self.selected_map = None
        self.camera_x = 0 # for horizontal scrolling
        self.camera_y = 0 # for vertical scrolling
        self.current_level = 0
        self.next_portal = pygame.Rect(2440, -40, 40, 40)  # x, y, width, height
        self.prev_portal = pygame.Rect(-5, -40, 40, 40)
        self.may_i_go = False
        self.portal_cooldown = 0
        self.two_player_stage = 0  # 0: P1 select, 1: P2 select, 2: map select
        self.two_player_winner = None
        self.p1_character = None
        self.p2_character = None
        self.tile_types_based_on_map = None
        self.enemy_projectiles = []
        self.enemies = []
        self.platform_blocks = []
        self.trap = []
        self.gift = []
        self.black_hole_active = False
        self.black_hole_x = 0
        self.black_hole_y = 0
        self.bh_og = self.bh.copy()
        self.last_change_time = time.time()
        self.change_blinking = 1
        self.width = WINDOW_WIDTH
        self.counter_for_blinking = 3
        self.boss_spawn_triggered = set()
        self.death_time = None
        self.game_over_shown = False
        self.difficulty = None
        self.move_sound_playing = False
        self.run_sound_playing = False
        self.arrow_sound_playing = False
        self.explosion_sound_playing = False
        self.fall_sound_playing = False
        self.fire_aim_sound_playing = False
        self.ice_sound_playing = False
        self.jump_sound_playing = False
        self.meteor_sound_playing = False
        self.ninja_punch_sound_playing = False
        self.sword_sound_playing = False
        self.wolf_aim_sound_playing = False
        self.wolf_attack_sound_playing = False

        # Create text buttons
        button_width = 300
        button_height = 80
        center_x = (WINDOW_WIDTH // 2) - (button_width // 2)

        # Moving tiles
        self.moving_tiles = []

        self.start_btn = TextButton(center_x-15, 230, button_width, button_height, "Start Game", "play")
        self.settings_btn = TextButton(center_x-10, 400, button_width, button_height, "Settings", "settings")
        self.quit_btn = TextButton(center_x-10, 500, button_width, button_height, "Quit", "quit")
        self.back_btn = TextButton(center_x-170, 510, 650, 120, "Back", "menu")
        self.tutorial_btn = TextButton(center_x-10, 315, button_width, button_height, "Tutorial", "tutorial")
        self.story_mode_btn = TextButton(center_x-170, 215, 650, 120, "Story Mode", "story_mode")
        self.two_player_btn = TextButton(center_x-170, 375, 650, 120, "Two Player", "choose_map")
        self.resume1_btn = TextButton(center_x-135, 220, button_width+270, button_height+30, "Resume", "story_mode")
        self.resume2_btn = TextButton(center_x-135, 220, button_width+270, button_height+30, "Resume", "choose_map")
        self.back1_btn = TextButton(center_x, 500, button_width, button_height, "Back", "resume1")
        self.back2_btn = TextButton(center_x, 500, button_width, button_height, "Back", "resume2")
        self.settings1_btn = TextButton(center_x-135, 335, button_width+270, button_height+30, "Settings", "Settings1")
        self.settings2_btn = TextButton(center_x-135, 335, button_width+270, button_height+30, "Settings", "Settings2")
        self.out_btn = TextButton(center_x-135, 450, button_width+270, button_height+30, "Exit", "menu")
        # Map Selection
        self.map_1_a = TextButton(10, 0, 312, 175, "", "map")
        self.map_1_b = TextButton(320, 0, 342, 175, "", "map")
        self.map_2_a = TextButton(633, 0, 312, 175, "", "map")
        self.map_2_b = TextButton(945, 0, 312, 175, "", "map")
        self.map_3_a = TextButton(10, 175, 312, 175, "", "map")
        self.map_3_b = TextButton(320, 175, 312, 175, "", "map")
        self.map_4_a = TextButton(633, 175, 312, 175, "", "map")
        self.map_4_b = TextButton(945, 175, 312, 175, "", "map")
        self.map_5_a = TextButton(10, 350, 312, 175, "", "map")
        self.map_5_b = TextButton(320, 350, 312, 175, "", "map")
        self.map_6_a = TextButton(633, 350, 312, 175, "", "map")
        self.map_6_b = TextButton(945, 350, 312, 175, "", "map")
        self.map_7_a = TextButton(10, 525, 312, 175, "", "map")
        self.map_7_b = TextButton(945, 525, 312, 175, "", "map")

        # Diff selection
        self.diff_easy = TextButton(center_x-225, 250, 740, 80, "", "easy")
        self.diff_medium = TextButton(center_x - 225, 350, 740, 80, "", "normal")
        self.diff_hard = TextButton(center_x - 225, 450, 740, 80, "", "hard")
        self.diff_nightmare = TextButton(center_x - 225, 530, 700, 80, "", "nightmare")
        self.bbaacckk = TextButton(center_x - 25, 620, 340, 50, "", "story_mode")

        # Character Info Buttons
        self.baack = TextButton(center_x + 10, 580, 260, 70, "", "play")
        self.char_info_1 = TextButton(center_x-35, 150, 300, 145, "", "Diff")
        self.char_info_2 = TextButton(70, 150, 300, 145, "", "Diff")
        self.char_info_3 = TextButton(825, 150, 300, 145, "", "Diff")
        self.char_info_4 = TextButton(center_x-35, 300, 300, 145, "", "Diff")
        self.char_info_5 = TextButton(80, 300, 300, 145, "", "Diff")
        self.char_info_6 = TextButton(825, 300, 300, 145, "", "Diff")
        self.char_info_7 = TextButton(center_x-35, 440, 300, 145, "", "Diff")
        self.char_info_8 = TextButton(825, 440, 300, 145, "" , "Diff")
        self.char_info_9 = TextButton(80, 440, 300, 145, "", "Diff")
        # Game objects
        self.arrow = Arrow(self.arrow_image, 55, 615, 25, 25)
        self.axe = Arrow(self.axe_img, 55, 615, 30, 30)
        self.fire = Arrow(self.char_fire_2_img, 55, 615, 60, 60)
        self.ffirre = Arrow(self.char_fire_img, 55, 615, 60, 60)
        self.spine = Arrow(self.spine_img, 55, 615, 20, 20)
        self.dart = Arrow(self.dart_img, 55, 615, 15, 15)
        self.kunai = Arrow(self.kunai_img, 55, 615, 20, 20)
        self.claw = Arrow(self.claw_img, 55, 615, 30, 30)
        self.arrow2 = Arrow(self.arrow_image, 55, 615, 25, 25)
        self.axe2 = Arrow(self.axe_img, 55, 615, 30, 30)
        self.fire2 = Arrow(self.char_fire_2_img, 55, 615, 60, 60)
        self.ffirre2 = Arrow(self.char_fire_img, 55, 615, 60, 60)
        self.spine2 = Arrow(self.spine_img, 55, 615, 20, 20)
        self.dart2 = Arrow(self.dart_img, 55, 615, 15, 15)
        self.kunai2 = Arrow(self.kunai_img, 55, 615, 20, 20)
        self.claw2 = Arrow(self.claw_img, 55, 615, 30, 30)
        # Load MAPS
        for map_config in MAPS:
            suffix = "" if map_config["id"] == 1 else f"_{map_config['id']}"
            data_name = f"level_data{suffix}"
            setattr(self, data_name, self.load_map(MAPS_DIR / map_config["csv"]))

    def _character_stat(self, ability, stat_name, fallback):
        character = CHARACTERS_BY_ABILITY.get(ability)
        if character is None:
            return fallback
        return character["gameplay_stats"].get(stat_name, fallback)

    def run(self):
        self.running = True
        while self.running:
            self.mouse_pos = pygame.mouse.get_pos()
            self._update_tile_types()
            self._sync_state_with_level()
            self._update_hover()
            self._handle_events()
            self._draw_screen()
            pygame.display.flip()
            self.clock.tick(FPS)

    def _update_tile_types(self):
        """Pick the tile count of the map currently being built."""
        if self.state == "first_map_a" or self.state =="first_map_b":
            self.tile_types_based_on_map = TILE_TYPES
        elif self.state == "second_map_a" or self.state == "second_map_b":
            self.tile_types_based_on_map = TILE_TYPES_2
        elif self.state == "third_map_a" or self.state == "third_map_b":
            self.tile_types_based_on_map = TILE_TYPES_3
        elif self.state == "fourth_map_a" or self.state == "fourth_map_b":
            self.tile_types_based_on_map = TILE_TYPES_4
        elif self.state == "fifth_map_a" or self.state == "fifth_map_b":
            self.tile_types_based_on_map = TILE_TYPES_5
        elif self.state == "sixth_map_a" or self.state == "sixth_map_b":
            self.tile_types_based_on_map = TILE_TYPES_6
        elif self.state == "seventh_map_a" or self.state == "seventh_map_b":
            self.tile_types_based_on_map = TILE_TYPES_7

    def _sync_state_with_level(self):
        """Keep the screen state in step with the current story level."""
        if self.state not in ["resume1", "resume2", "Settings1", "Settings2", "settings"]:
            if self.current_level == -1:
                    self.statue = "play"
            elif self.current_level == 1:
                    self.state = "first_map"
            elif self.current_level == 2:
                    self.state = "second_map"
            elif self.current_level == 3:
                    self.state = "third_map"
            elif self.current_level == 4:
                    self.state = "fourth_map"
            elif self.current_level == 5:
                    self.state = "fifth_map"
            elif self.current_level == 6:
                    self.state = "sixth_map"
            elif self.current_level == 7:
                    self.state = "seventh_map"

    def _update_hover(self):
        """Highlight the button under the mouse for the current screen."""
        if self.state == 'menu':
            self._update_hover_menu()
        elif self.state == 'settings':
            self._update_hover_settings()
        elif self.state == 'Settings1':
            self._update_hover_settings1()
        elif self.state == 'Settings2':
            self._update_hover_settings2()
        elif self.state == 'play':
            self._update_hover_play()
        elif self.state == 'resume1':
            self._update_hover_resume1()
        elif self.state == 'resume2':
            self._update_hover_resume2()
        elif self.state == 'story_mode':
            self._update_hover_story_mode()
        elif self.state == 'choose_map':
            self._update_hover_choose_map()
        elif self.state == 'Diff':
            self._update_hover_diff()
        elif self.state == 'tutorial':
            self._update_hover_tutorial()

    def _handle_events(self):
        """Dispatch every pending Pygame event to the handler of the current screen."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if self.state == 'menu':
                self._on_event_menu(event)
            elif self.state == 'settings':
                self._on_event_settings(event)
            elif self.state == 'Settings1':
                self._on_event_settings1(event)
            elif self.state == 'Settings2':
                self._on_event_settings2(event)
            elif self.state == 'play' or self.current_level == -1:
                self._on_event_play(event)
            elif self.state == 'story_mode':
                self._on_event_story_mode(event)
            elif self.state == 'Diff':
                self._on_event_diff(event)
            elif self.state == 'first_map' or self.current_level == 1:
                self._on_event_first_map(event)
            elif self.state == 'second_map' or self.current_level == 2:
                self._on_event_second_map(event)
            elif self.state == 'third_map' or self.current_level == 3:
                self._on_event_third_map(event)
            elif self.state == 'fourth_map' or self.current_level == 4:
                self._on_event_fourth_map(event)
            elif self.state == 'fifth_map' or self.current_level == 5:
                self._on_event_fifth_map(event)
            elif self.state == 'sixth_map' or self.current_level == 6:
                self._on_event_sixth_map(event)
            elif self.state == 'seventh_map' or self.current_level == 7:
                self._on_event_seventh_map(event)
            elif self.state == 'choose_map':
                self._on_event_choose_map(event)
            elif self.state == 'two_player_match':
                self._on_event_two_player_match(event)
            elif self.state == 'tutorial':
                self._on_event_tutorial(event)
            elif self.state == 'resume1':
                self._on_event_resume1(event)
            elif self.state == 'resume2':
                self._on_event_resume2(event)

    def _draw_screen(self):
        """Draw the screen that matches the current state."""
        if self.state == 'menu':
            self._draw_screen_menu()
        elif self.state == 'settings' or self.state == 'Settings1' or self.state == 'Settings2':
            self._draw_screen_settings()
        elif self.state == 'play':
            self._draw_screen_play()
        elif self.state == 'tutorial':
            self._draw_screen_tutorial()
        elif self.state == 'story_mode':
            self._draw_screen_story_mode()
        elif self.state == 'Diff':
            self._draw_screen_diff()
        elif self.state == 'choose_map':
            self._draw_screen_choose_map()
        elif self.state == 'two_player_match':
            self._draw_screen_two_player_match()
        elif self.state == 'resume1':
            self._draw_screen_resume1()
        elif self.state == 'resume2':
            self._draw_screen_resume2()
        elif self.state == 'first_map' or self.current_level == 1:
            self._draw_screen_first_map()
        elif self.state == 'second_map' or self.current_level == 2:
            self._draw_screen_second_map()
        elif self.state == 'third_map' or self.current_level == 3:
            self._draw_screen_third_map()
        elif self.state == 'fourth_map' or self.current_level == 4:
            self._draw_screen_fourth_map()
        elif self.state == 'fifth_map' or self.current_level == 5:
            self._draw_screen_fifth_map()
        elif self.state == 'sixth_map' or self.current_level == 6:
            self._draw_screen_sixth_map()
        elif self.state == 'seventh_map' or self.current_level == 7:
            self._draw_screen_seventh_map()
        elif self.state == 'map':
            self._draw_screen_map()

    def _update_hover_menu(self):
        self.start_btn.check_hover(self.mouse_pos)
        self.settings_btn.check_hover(self.mouse_pos)
        self.quit_btn.check_hover(self.mouse_pos)
        self.tutorial_btn.check_hover(self.mouse_pos)

    def _update_hover_settings(self):
        self.back_btn.check_hover(self.mouse_pos)

    def _update_hover_settings1(self):
        self.back1_btn.check_hover(self.mouse_pos)

    def _update_hover_settings2(self):
        self.back2_btn.check_hover(self.mouse_pos)

    def _update_hover_play(self):
        self.story_mode_btn.check_hover(self.mouse_pos)
        self.two_player_btn.check_hover(self.mouse_pos)
        self.back_btn.check_hover(self.mouse_pos)

    def _update_hover_resume1(self):
        self.resume1_btn.check_hover(self.mouse_pos)
        self.settings1_btn.check_hover(self.mouse_pos)
        self.out_btn.check_hover(self.mouse_pos)

    def _update_hover_resume2(self):
        self.resume2_btn.check_hover(self.mouse_pos)
        self.settings2_btn.check_hover(self.mouse_pos)
        self.out_btn.check_hover(self.mouse_pos)

    def _update_hover_story_mode(self):
        self.char_info_1.check_hover(self.mouse_pos)
        self.char_info_2.check_hover(self.mouse_pos)
        self.char_info_3.check_hover(self.mouse_pos)
        self.char_info_4.check_hover(self.mouse_pos)
        self.char_info_5.check_hover(self.mouse_pos)
        self.char_info_6.check_hover(self.mouse_pos)
        self.char_info_7.check_hover(self.mouse_pos)
        self.char_info_8.check_hover(self.mouse_pos)
        self.char_info_9.check_hover(self.mouse_pos)
        self.baack.check_hover(self.mouse_pos)

    def _update_hover_choose_map(self):
        if self.two_player_stage == 0 or self.two_player_stage == 1:
            self.char_info_1.check_hover(self.mouse_pos)
            self.char_info_2.check_hover(self.mouse_pos)
            self.char_info_3.check_hover(self.mouse_pos)
            self.char_info_4.check_hover(self.mouse_pos)
            self.char_info_5.check_hover(self.mouse_pos)
            self.char_info_6.check_hover(self.mouse_pos)
            self.char_info_7.check_hover(self.mouse_pos)
            self.char_info_8.check_hover(self.mouse_pos)
            self.char_info_9.check_hover(self.mouse_pos)
            self.baack.check_hover(self.mouse_pos)
        elif self.two_player_stage == 2:
            self.map_1_a.check_hover(self.mouse_pos)
            self.map_1_b.check_hover(self.mouse_pos)
            self.map_2_a.check_hover(self.mouse_pos)
            self.map_2_b.check_hover(self.mouse_pos)
            self.map_3_a.check_hover(self.mouse_pos)
            self.map_3_b.check_hover(self.mouse_pos)
            self.map_4_a.check_hover(self.mouse_pos)
            self.map_4_b.check_hover(self.mouse_pos)
            self.map_5_a.check_hover(self.mouse_pos)
            self.map_5_b.check_hover(self.mouse_pos)
            self.map_6_a.check_hover(self.mouse_pos)
            self.map_6_b.check_hover(self.mouse_pos)
            self.map_7_a.check_hover(self.mouse_pos)
            self.map_7_b.check_hover(self.mouse_pos)

    def _update_hover_diff(self):
        self.diff_easy.check_hover(self.mouse_pos)
        self.diff_medium.check_hover(self.mouse_pos)
        self.diff_hard.check_hover(self.mouse_pos)
        self.diff_nightmare.check_hover(self.mouse_pos)
        self.bbaacckk.check_hover(self.mouse_pos)

    def _update_hover_tutorial(self):
        self.baack.check_hover(self.mouse_pos)

    def _on_event_menu(self, event):
        action = None
        for btn in [self.start_btn, self.settings_btn, self.tutorial_btn, self.quit_btn]:
            result = btn.handle_event(event)
            if result:
                action = result
                break

        if action == "play":
            self.state = "play"
        elif action == "settings":
            self.state = "settings"
        elif action == "tutorial":
            self.state = "tutorial"
            self.tutorial_phase = 0
            self.tutorial_character_selected = False
            self.selected_character = None
        elif action == "quit":
            self.running = False

    def _on_event_settings(self, event):
        if self.back_btn.handle_event(event) == "menu":
            self.state = "menu"

    def _on_event_settings1(self, event):
        if self.back1_btn.handle_event(event) == "resume1":
            self.state = "resume1"

    def _on_event_settings2(self, event):
        if self.back2_btn.handle_event(event) == "resume2":
            self.state = "resume2"

    def _on_event_play(self, event):
        action = None
        for btn in [self.story_mode_btn, self.two_player_btn]:
            result = btn.handle_event(event)
            if result:
                action = result
                break
        if self.back_btn.handle_event(event) == "menu":
            self.state = "menu"

        if action == "story_mode":
            self.state = "story_mode"
        elif action == "choose_map":
            self.state = "choose_map"

    def _on_event_story_mode(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
        # Check which character was clicked
            if self.char_info_1.rect.collidepoint(event.pos):
                self.char_for_specific_ability = "wizard"
                self.selected_character = self.char_1_img
                self.selected_character = Player(self.selected_character, 60, 540, 100, 100, "wizard", game=self)
                self.state = "Diff"
            elif self.char_info_2.rect.collidepoint(event.pos):
                self.char_for_specific_ability = "witch"
                self.selected_character = self.char_2_img
                self.selected_character = Player(self.selected_character, 60, 540, 100, 100, "witch", game=self)
                self.state = "Diff"
            elif self.char_info_3.rect.collidepoint(event.pos):
                self.char_for_specific_ability = "knight"
                self.selected_character = self.char_3_img
                self.selected_character = Player(self.selected_character, 60, 540, 100, 100, "knight", game=self)
                self.state = "Diff"
            elif self.char_info_4.rect.collidepoint(event.pos):
                self.char_for_specific_ability = "ox"
                self.selected_character = self.char_4_img
                self.selected_character = Player(self.selected_character, 60, 540, 100, 100, "ox", game=self)
                self.state = "Diff"
            elif self.char_info_5.rect.collidepoint(event.pos):
                self.char_for_specific_ability = "archer"
                self.selected_character = self.char_5_img
                self.selected_character = Player(self.selected_character, 60, 540, 100, 100, "archer", game=self)
                self.state = "Diff"
            elif self.char_info_6.rect.collidepoint(event.pos):
                self.char_for_specific_ability = "samurai"
                self.selected_character = self.char_6_img
                self.selected_character = Player(self.selected_character, 60, 540, 100, 100, "samurai", game=self)
                self.state = "Diff"
            elif self.char_info_7.rect.collidepoint(event.pos):
                self.char_for_specific_ability = "samurai leader"
                self.selected_character = self.char_7_img
                self.selected_character = Player(self.selected_character, 60, 540, 100, 100, "samurai leader", game=self)
                self.state = "Diff"
            elif self.char_info_8.rect.collidepoint(event.pos):
                self.char_for_specific_ability = "werewolf"
                self.selected_character = self.char_9_img
                self.selected_character = Player(self.selected_character, 60, 540, 100, 100, "werewolf", game=self)
                self.state = "Diff"
            elif self.char_info_9.rect.collidepoint(event.pos):
                self.char_for_specific_ability = "crow"
                self.selected_character = self.char_8_img
                self.selected_character = Player(self.selected_character, 60, 540, 100, 100, "crow", game=self)
                self.state = "Diff"

            if self.baack.handle_event(event) == "play":
                self.state = "play"

    def _on_event_diff(self, event):
        action = None
        for btn in [self.diff_easy, self.diff_medium, self.diff_hard, self.diff_nightmare]:
            result = btn.handle_event(event)
            if result:
                action = result
                break
        if self.bbaacckk.handle_event(event) == "story_mode":
            self.state = "story_mode"

        if action == "easy":
            self.difficulty = "easy"
            self.state = "first_map"
        elif action == "normal":
            self.difficulty = "normal"
            self.state = "first_map"
        elif action == "hard":
            self.difficulty = "hard"
            self.state = "first_map"
        elif action == "nightmare":
            self.difficulty = "nightmare"
            self.state = "first_map"

    def _on_event_first_map(self, event):
        if not self.map_ready:
            self.build_map(1, diff=self.difficulty)
            self.map_ready = True

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.paused_from = "first_map"
                self.state = "resume1"

    def _on_event_second_map(self, event):
        if not self.map_ready:
            self.build_map(2, diff=self.difficulty)
            self.map_ready = True

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.paused_from = self.state
                self.state = "resume1"

    def _on_event_third_map(self, event):
        if not self.map_ready:
            self.build_map(3, diff=self.difficulty)
            self.map_ready = True
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.paused_from = self.state
                self.state = "resume1"

    def _on_event_fourth_map(self, event):
        if not self.map_ready:
            self.build_map(4, diff=self.difficulty)
            self.map_ready = True
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.paused_from = self.state
                self.state = "resume1"

    def _on_event_fifth_map(self, event):
        if not self.map_ready:
            self.build_map(5, diff=self.difficulty)
            self.map_ready = True

        if event.type == pygame.KEYDOWN:
           if event.key == pygame.K_ESCAPE:
               self.paused_from = self.state
               self.state = "resume1"

    def _on_event_sixth_map(self, event):
        if not self.map_ready:
            self.build_map(6, diff=self.difficulty)
            self.map_ready = True

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.paused_from = self.state
                self.state = "resume1"

    def _on_event_seventh_map(self, event):
        if not self.map_ready:
            self.build_map(7, diff=self.difficulty)
            self.map_ready = True

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.paused_from = self.state
                self.state = "resume1"

        if event.type == OPENAI_REPLY_EVENT:
            taunt_text = event.reply  # The GPT reply
            self.boss_taunt_text = taunt_text
            self.boss_taunt_timer = pygame.time.get_ticks()

    def _on_event_choose_map(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.two_player_stage == 0:
                # Player 1 choosing
                if self.char_info_1.rect.collidepoint(event.pos):
                    self.p1_character = self.char_1_img
                    self.two_player_stage = 1
                    self.char_for_specific_ability1 = "wizard"
                elif self.char_info_2.rect.collidepoint(event.pos):
                    self.p1_character = self.char_2_img
                    self.two_player_stage = 1
                    self.char_for_specific_ability1 = "witch"
                elif self.char_info_3.rect.collidepoint(event.pos):
                    self.p1_character = self.char_3_img
                    self.two_player_stage = 1
                    self.char_for_specific_ability1 = "knight"
                elif self.char_info_4.rect.collidepoint(event.pos):
                    self.p1_character = self.char_4_img
                    self.two_player_stage = 1
                    self.char_for_specific_ability1 = "ox"
                elif self.char_info_5.rect.collidepoint(event.pos):
                    self.p1_character = self.char_5_img
                    self.two_player_stage = 1
                    self.char_for_specific_ability1 = "archer"
                elif self.char_info_6.rect.collidepoint(event.pos):
                    self.p1_character = self.char_6_img
                    self.two_player_stage = 1
                    self.char_for_specific_ability1 = "samurai"
                elif self.char_info_7.rect.collidepoint(event.pos):
                    self.p1_character = self.char_7_img
                    self.two_player_stage = 1
                    self.char_for_specific_ability1 = "samurai leader"
                elif self.char_info_8.rect.collidepoint(event.pos):
                    self.p1_character = self.char_8_img
                    self.two_player_stage = 1
                    self.char_for_specific_ability1 = "werewolf"
                elif self.char_info_9.rect.collidepoint(event.pos):
                    self.p1_character = self.char_9_img
                    self.two_player_stage = 1
                    self.char_for_specific_ability1 = "crow"

                if self.baack.handle_event(event) == "play":
                    self.two_player_stage = 0
                    self.state = "play"

            elif self.two_player_stage == 1:
                # Player 2 choosing
                if self.char_info_1.rect.collidepoint(event.pos):
                    self.p2_character = self.char_1_img
                    self.two_player_stage = 2
                    self.char_for_specific_ability2 = "wizard"
                elif self.char_info_2.rect.collidepoint(event.pos):
                    self.p2_character = self.char_2_img
                    self.two_player_stage = 2
                    self.char_for_specific_ability2 = "witch"
                elif self.char_info_3.rect.collidepoint(event.pos):
                    self.p2_character = self.char_3_img
                    self.two_player_stage = 2
                    self.char_for_specific_ability2 = "knight"
                elif self.char_info_4.rect.collidepoint(event.pos):
                    self.p2_character = self.char_4_img
                    self.two_player_stage = 2
                    self.char_for_specific_ability2 = "ox"
                elif self.char_info_5.rect.collidepoint(event.pos):
                    self.p2_character = self.char_5_img
                    self.two_player_stage = 2
                    self.char_for_specific_ability2 = "archer"
                elif self.char_info_6.rect.collidepoint(event.pos):
                    self.p2_character = self.char_6_img
                    self.two_player_stage = 2
                    self.char_for_specific_ability2 = "samurai"
                elif self.char_info_7.rect.collidepoint(event.pos):
                    self.p2_character = self.char_7_img
                    self.two_player_stage = 2
                    self.char_for_specific_ability2 = "samurai leader"
                elif self.char_info_8.rect.collidepoint(event.pos):
                    self.p2_character = self.char_8_img
                    self.two_player_stage = 2
                    self.char_for_specific_ability2 = "werewolf"
                elif self.char_info_9.rect.collidepoint(event.pos):
                    self.p2_character = self.char_9_img
                    self.two_player_stage = 2
                    self.char_for_specific_ability2 = "crow"

                if self.baack.handle_event(event) == "play":
                    self.two_player_stage = 0
                    self.state = "play"

            elif self.two_player_stage == 2:
                if self.map_1_a.rect.collidepoint(event.pos):
                    self.selected_map = "first_map_a"
                    self.state = "two_player_match"
                elif self.map_1_b.rect.collidepoint(event.pos):
                    self.selected_map = "first_map_b"
                    self.state = "two_player_match"
                elif self.map_2_a.rect.collidepoint(event.pos):
                    self.selected_map = "second_map_a"
                    self.state = "two_player_match"
                elif self.map_2_b.rect.collidepoint(event.pos):
                    self.selected_map = "second_map_b"
                    self.state = "two_player_match"
                elif self.map_3_a.rect.collidepoint(event.pos):
                    self.selected_map = "third_map_a"
                    self.state = "two_player_match"
                elif self.map_3_b.rect.collidepoint(event.pos):
                    self.selected_map = "third_map_b"
                    self.state = "two_player_match"
                elif self.map_4_a.rect.collidepoint(event.pos):
                    self.selected_map = "fourth_map_a"
                    self.state = "two_player_match"
                elif self.map_4_b.rect.collidepoint(event.pos):
                    self.selected_map = "fourth_map_b"
                    self.state = "two_player_match"
                elif self.map_5_a.rect.collidepoint(event.pos):
                    self.selected_map = "fifth_map_a"
                    self.state = "two_player_match"
                elif self.map_5_b.rect.collidepoint(event.pos):
                    self.selected_map = "fifth_map_b"
                    self.state = "two_player_match"
                elif self.map_6_a.rect.collidepoint(event.pos):
                    self.selected_map = "sixth_map_a"
                    self.state = "two_player_match"
                elif self.map_6_b.rect.collidepoint(event.pos):
                    self.selected_map = "sixth_map_b"
                    self.state = "two_player_match"
                elif self.map_7_a.rect.collidepoint(event.pos):
                    self.selected_map = "seventh_map_a"
                    self.state = "two_player_match"
                elif self.map_7_b.rect.collidepoint(event.pos):
                    self.selected_map = "seventh_map_b"
                    self.state = "two_player_match"

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state = "resume2"

    def _on_event_two_player_match(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.paused_from = "two_player_match"
                self.state = "resume2"
            elif event.key == pygame.K_r and self.two_player_winner is not None:
                self.reset_to_menu()

    def _on_event_tutorial(self, event):
        if not self.tutorial_character_selected:
            # Handle character selection in tutorial
            if event.type == pygame.MOUSEBUTTONDOWN:
                # Check which character was clicked
                if self.char_info_1.rect.collidepoint(event.pos):
                    self.char_for_specific_ability = "wizard"
                    self.tutorial_character_selected = True
                elif self.char_info_2.rect.collidepoint(event.pos):
                    self.char_for_specific_ability = "witch"
                    self.tutorial_character_selected = True
                elif self.char_info_3.rect.collidepoint(event.pos):
                    self.char_for_specific_ability = "knight"
                    self.tutorial_character_selected = True
                elif self.char_info_4.rect.collidepoint(event.pos):
                    self.char_for_specific_ability = "ox"
                    self.tutorial_character_selected = True
                elif self.char_info_5.rect.collidepoint(event.pos):
                    self.char_for_specific_ability = "archer"
                    self.tutorial_character_selected = True
                elif self.char_info_6.rect.collidepoint(event.pos):
                    self.char_for_specific_ability = "samurai"
                    self.tutorial_character_selected = True
                elif self.char_info_7.rect.collidepoint(event.pos):
                    self.char_for_specific_ability = "samurai leader"
                    self.tutorial_character_selected = True
                elif self.char_info_8.rect.collidepoint(event.pos):
                    self.char_for_specific_ability = "werewolf"
                    self.tutorial_character_selected = True
                elif self.char_info_9.rect.collidepoint(event.pos):
                    self.char_for_specific_ability = "crow"
                    self.tutorial_character_selected = True

                if self.baack.handle_event(event) == "play":
                    self.tutorial_character_selected = False
                    self.state = "menu"

        # Handle map selection for tutorial
        elif not self.tutorial_map_selection:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.map_1_a.rect.collidepoint(event.pos):
                    #self.state = "map"
                    self.selected_map = "first_map_a"
                    self.tutorial_map_selection = True
                    self.load_tile_images(TILE_TYPES, "first_map")
                    self.build_map(1, )
                    self.handle_map("first_map", False)

                elif self.map_1_b.rect.collidepoint(event.pos):
                    #self.state = "map"
                    self.selected_map = "first_map_b"
                    self.tutorial_map_selection = True
                    self.load_tile_images(TILE_TYPES, "first_map")
                    self.build_map(1, )
                    self.handle_map("first_map", False)

                elif self.map_2_a.rect.collidepoint(event.pos):
                    #self.state = "map"
                    self.selected_map = "second_map_a"
                    self.tutorial_map_selection = True
                    self.load_tile_images(TILE_TYPES_2, "second_map")
                    self.build_map(2, )
                    self.handle_map("second_map", False)
                elif self.map_2_b.rect.collidepoint(event.pos):
                    #self.state = "map"
                    self.selected_map = "second_map_b"
                    self.tutorial_map_selection = True
                    self.load_tile_images(TILE_TYPES_2, "second_map")
                    self.build_map(2, )
                    self.handle_map("second_map", False)
                elif self.map_3_a.rect.collidepoint(event.pos):
                    #self.state = "map"
                    self.selected_map = "third_map_a"
                    self.tutorial_map_selection = True
                    self.load_tile_images(TILE_TYPES_3, "third_map")
                    self.build_map(3, )
                    self.handle_map("third_map", False)
                elif self.map_3_b.rect.collidepoint(event.pos):
                    #self.state = "map"
                    self.selected_map = "third_map_b"
                    self.tutorial_map_selection = True
                    self.load_tile_images(TILE_TYPES_3, "third_map")
                    self.build_map(3, )
                    self.handle_map("third_map", False)
                elif self.map_4_a.rect.collidepoint(event.pos):
                    #self.state = "map"
                    self.selected_map = "fourth_map_a"
                    self.tutorial_map_selection = True
                    self.load_tile_images(TILE_TYPES_4, "fourth_map")
                    self.build_map(4, )
                    self.handle_map("fourth_map", False)
                elif self.map_4_b.rect.collidepoint(event.pos):
                    #self.state = "map"
                    self.selected_map = "fourth_map_b"
                    self.tutorial_map_selection = True
                    self.load_tile_images(TILE_TYPES_4, "fourth_map")
                    self.build_map(4, )
                    self.handle_map("fourth_map", False)
                elif self.map_5_a.rect.collidepoint(event.pos):
                    #self.state = "map"
                    self.selected_map = "fifth_map_a"
                    self.tutorial_map_selection = True
                    self.load_tile_images(TILE_TYPES_5, "fifth_map")
                    self.build_map(5, )
                    self.handle_map("fifth_map", False)
                elif self.map_5_b.rect.collidepoint(event.pos):
                    #self.state = "map"
                    self.selected_map = "fifth_map_b"
                    self.tutorial_map_selection = True
                    self.load_tile_images(TILE_TYPES_5, "fifth_map")
                    self.build_map(5, )
                    self.handle_map("fifth_map", False)
                elif self.map_6_a.rect.collidepoint(event.pos):
                    #self.state = "map"
                    self.selected_map = "sixth_map_a"
                    self.tutorial_map_selection = True
                    self.load_tile_images(TILE_TYPES_6, "sixth_map")
                    self.build_map(6, )
                    self.handle_map("sixth_map", False)
                elif self.map_6_b.rect.collidepoint(event.pos):
                    #self.state = "map"
                    self.selected_map = "sixth_map_b"
                    self.tutorial_map_selection = True
                    self.load_tile_images(TILE_TYPES_6, "sixth_map")
                    self.build_map(6, )
                    self.handle_map("sixth_map", False)
                elif self.map_7_a.rect.collidepoint(event.pos):
                    #self.state = "map"
                    self.selected_map = "seventh_map_a"
                    self.tutorial_map_selection = True
                    self.load_tile_images(TILE_TYPES_7, "seventh_map")
                    self.build_map(7, )
                    self.handle_map("seventh_map", False)
                elif self.map_7_b.rect.collidepoint(event.pos):
                    #self.state = "map"
                    self.selected_map = "seventh_map_b"
                    self.tutorial_map_selection = True
                    self.load_tile_images(TILE_TYPES_7, "seventh_map")
                    self.build_map(7, )
                    self.handle_map("seventh_map", False)

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.paused_from = "tutorial"
                    self.state = "resume1"

        else:
            # Handle tutorial progression
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.paused_from = "tutorial"
                    self.state = "resume1"
                    if self.tutorial_phase >= 3:
                        self.tutorial_character_selected = False
                        self.tutorial_phase = 0
                # Progress tutorial phases based on player actions
                elif event.key in [pygame.K_a, pygame.K_d] and self.tutorial_phase == 0:
                    self.tutorial_phase = 1
                elif event.key == pygame.K_SPACE and self.tutorial_phase == 1:
                    self.tutorial_phase = 2
                elif (event.key == pygame.K_w and self.tutorial_phase == 2):
                    self.tutorial_phase = 3
                elif (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.tutorial_phase == 2):
                    self.tutorial_phase = 3
                elif event.key == pygame.K_s and self.tutorial_phase == 3:
                    self.tutorial_phase = 4
                elif event.key == pygame.K_q and self.tutorial_phase == 4:
                    self.tutorial_phase = 5
                elif (event.key == pygame.K_f and self.tutorial_phase == 5):
                    self.tutorial_phase = 6
                elif (event.type == pygame.MOUSEBUTTONDOWN and event.button == 3 and self.tutorial_phase == 5):
                    self.tutorial_phase = 6
                elif (event.key == pygame.K_LSHIFT and self.tutorial_phase == 6):
                    self.tutorial_phase = 7
                elif (event.type == pygame.MOUSEBUTTONDOWN and event.button == 2 and self.tutorial_phase == 6):
                    self.tutorial_phase = 7

    def _on_event_resume1(self, event):
        action = None
        for btn in [self.resume1_btn, self.settings1_btn, self.out_btn]:
            result = btn.handle_event(event)
            if result:
                action = result
                break

        if action == "story_mode":
            if self.paused_from == "tutorial":
                self.state = "tutorial"
            elif self.paused_from in [
                    "first_map", "second_map", "third_map", "fourth_map",
                    "fifth_map", "sixth_map", "seventh_map"
                ]:
                    self.state = self.paused_from
            else:
                self.state = "story_mode"
        elif action == "Settings1":
            self.state = "Settings1"
        elif action == "menu":
            self.reset_to_menu()

    def _on_event_resume2(self, event):
        action = None
        for btn in [self.resume2_btn, self.settings2_btn, self.out_btn]:
            result = btn.handle_event(event)
            if result:
                action = result
                break

        if action == "choose_map":
            if self.paused_from == "two_player_match":
                self.state = "two_player_match"
            else:
                self.state = "choose_map"
        elif action == "Settings2":
            self.state = "Settings2"
        elif action == "menu":
            self.reset_to_menu()

    def _draw_screen_menu(self):
        self.draw_menu()

    def _draw_screen_settings(self):
        self.draw_settings()

    def _draw_screen_play(self):
        self.handle_play()

    def _draw_screen_tutorial(self):
        self.handle_tutorial(self.char_for_specific_ability)

    def _draw_screen_story_mode(self):
        self.handle_story_mode()

    def _draw_screen_diff(self):
        self.handle_difficulty()

    def _draw_screen_choose_map(self):
        if self.two_player_stage == 0:
            self.draw_two_player_char_select(1)
        elif self.two_player_stage == 1:
            self.draw_two_player_char_select(2)
        elif self.two_player_stage == 2:
            self.handle_choose_map()

    def _draw_screen_two_player_match(self):
        if (
            not self.map_ready
            or self.selected_character2 is None
            or self.selected_character3 is None
        ):
            if self.selected_map.startswith("first_map"):
                self.tile_types_based_on_map = TILE_TYPES
            elif self.selected_map.startswith("second_map"):
                self.tile_types_based_on_map = TILE_TYPES_2
            elif self.selected_map.startswith("third_map"):
                self.tile_types_based_on_map = TILE_TYPES_3
            elif self.selected_map.startswith("fourth_map"):
                self.tile_types_based_on_map = TILE_TYPES_4
            elif self.selected_map.startswith("fifth_map"):
                self.tile_types_based_on_map = TILE_TYPES_5
            elif self.selected_map.startswith("sixth_map"):
                self.tile_types_based_on_map = TILE_TYPES_6
            else:
                self.tile_types_based_on_map = TILE_TYPES_7
            self.load_tile_images(self.tile_types_based_on_map, self.selected_map)
        self.handle_two_player_match(self.p1_character, self.p2_character, self.selected_map, self.char_for_specific_ability1, self.char_for_specific_ability2)

    def _draw_screen_resume1(self):
        self.draw_resume1()

    def _draw_screen_resume2(self):
        self.draw_resume2()

    def _draw_screen_first_map(self):
        self.load_tile_images(TILE_TYPES, "first_map")
        self.handle_map("first_map", True)

    def _draw_screen_second_map(self):
        self.load_tile_images(TILE_TYPES_2, self.state)
        self.handle_map(self.state, True)

    def _draw_screen_third_map(self):
        self.load_tile_images(TILE_TYPES_3, self.state)
        self.handle_map(self.state, True)

    def _draw_screen_fourth_map(self):
        self.load_tile_images(TILE_TYPES_4, self.state)
        self.handle_map(self.state, True)

    def _draw_screen_fifth_map(self):
        self.load_tile_images(TILE_TYPES_5, self.state)
        self.handle_map(self.state, True)

    def _draw_screen_sixth_map(self):
        self.load_tile_images(TILE_TYPES_6, self.state)
        self.handle_map(self.state, True)

    def _draw_screen_seventh_map(self):
        self.load_tile_images(TILE_TYPES_7, self.state)
        self.handle_map(self.state, True)

    def _draw_screen_map(self):
        if self.selected_map == "first_map_a":
            self.load_tile_images(TILE_TYPES, "first_map")
            self.handle_map("first_map", False)
        elif self.selected_map == "first_map_b":
            self.load_tile_images(TILE_TYPES, "first_map")
            self.handle_map("first_map", False)
        elif self.selected_map == "second_map_a":
            self.load_tile_images(TILE_TYPES_2, "second_map")
            self.handle_map("second_map", False)
        elif self.selected_map == "second_map_b":
            self.load_tile_images(TILE_TYPES_2, "second_map")
            self.handle_map("second_map", False)
        elif self.selected_map == "third_map_a":
            self.load_tile_images(TILE_TYPES_3, "third_map")
            self.handle_map("third_map", False)
        elif self.selected_map == "third_map_b":
            self.load_tile_images(TILE_TYPES_3, "third_map")
            self.handle_map("third_map", False)
        elif self.selected_map == "fourth_map_a":
            self.load_tile_images(TILE_TYPES_4, "fourth_map")
            self.handle_map("fourth_map", False)
        elif self.selected_map == "fourth_map_b":
            self.load_tile_images(TILE_TYPES_4, "fourth_map")
            self.handle_map("fourth_map", False)
        elif self.selected_map == "fifth_map_a":
            self.load_tile_images(TILE_TYPES_5, "fifth_map")
            self.handle_map("fifth_map", False)
        elif self.selected_map == "fifth_map_b":
            self.load_tile_images(TILE_TYPES_5, "fifth_map")
            self.handle_map("fifth_map", False)
        elif self.selected_map == "sixth_map_a":
            self.load_tile_images(TILE_TYPES_6, "sixth_map")
            self.handle_map("sixth_map", False)
        elif self.selected_map == "sixth_map_b":
            self.load_tile_images(TILE_TYPES_6, "sixth_map")
            self.handle_map("sixth_map", False)
        elif self.selected_map == "seventh_map_a":
            self.load_tile_images(TILE_TYPES_7, "seventh_map")
            self.handle_map("seventh_map", False)
        elif self.selected_map == "seventh_map_b":
            self.load_tile_images(TILE_TYPES_7, "seventh_map")
            self.handle_map("seventh_map", False)


    def draw_menu(self):
        self.draw("menu")

    def draw_resume1(self):
        self.draw("resume")

    def draw_resume2(self):
        self.draw("resume")

    def draw_settings(self):
        self.draw("settings")

        title = font_large.render("SETTINGS", True, BLACK)
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 70))
        self.screen.blit(title, title_rect)

        single_player_title = font_medium.render("Single Player", True, BLACK)
        self.screen.blit(single_player_title, (55, 155))
        options = [
            "Use A-D to move left-right",
            "SPACE to jump",
            "Left Click to shoot",
            "ESC to pause"
        ]
        for i, option in enumerate(options):
            text = font_small.render(option, True, TEXT_COLOR)
            self.screen.blit(text, (55, 220 + i * 48))

        guide_title = font_medium.render("1v1 Controls", True, BLACK)
        self.screen.blit(guide_title, guide_title.get_rect(center=(925, 160)))
        pygame.draw.line(self.screen, GRAY, (600, 150), (600, 485), 2)

        player1_title = font_small.render("Player 1", True, BLACK)
        player2_title = font_small.render("Player 2", True, BLACK)
        self.screen.blit(player1_title, (640, 215))
        self.screen.blit(player2_title, (950, 215))

        player1_controls = [
            "A / D: Move",
            "Space: Jump",
            "W: Shoot",
            "F: Melee",
            "Left Shift: Ability",
            "Q: Collect power-up",
            "S: Fast fall",
        ]
        player2_controls = [
            "Left / Right: Move",
            "Up: Jump",
            "Right Ctrl: Shoot",
            "Slash (/): Melee",
            "Right Shift: Ability",
            "Right Alt: Collect power-up",
            "Down: Fast fall",
        ]
        for i, control in enumerate(player1_controls):
            text = self.settings_guide_font.render(control, True, TEXT_COLOR)
            self.screen.blit(text, (640, 258 + i * 32))
        for i, control in enumerate(player2_controls):
            text = self.settings_guide_font.render(control, True, TEXT_COLOR)
            self.screen.blit(text, (950, 258 + i * 32))

        self.back_btn.draw(self.screen)

    def _handle_black_hole(self, char):
        black_hole_bullet = next(
            (
                bullet
                for bullet in self.enemy_projectiles
                if getattr(bullet, "type", None) == "black hole" and bullet.active
            ),
            None,
        )
        if black_hole_bullet is None:
            return

        scroll_speed = 1
        self.black_hole_x = black_hole_bullet.rect.x
        self.black_hole_y = black_hole_bullet.rect.y
        self.enemies = [
            enemy
            for enemy in self.enemies
            if isinstance(enemy, BossFight) or enemy.rect.right > self.black_hole_x
        ]
        if self.powerups:
            self.powerups = [
                powerup
                for powerup in self.powerups
                if powerup.rect.right > self.black_hole_x
            ]
        self.enemy_projectiles = [
            bullet
            for bullet in self.enemy_projectiles
            if bullet.rect.right > self.black_hole_x or bullet.type == "black hole"
        ]
        for enemy in self.enemies:
            enemy.rect.x -= scroll_speed + 2
        if self.powerups:
            for powerup in self.powerups:
                powerup.rect.x -= scroll_speed
        for bullet in self.enemy_projectiles:
            if bullet.type != "black hole":
                bullet.rect.x -= scroll_speed
        char.rect.x -= scroll_speed

        current_time = time.time()
        if current_time - self.last_change_time >= self.change_blinking:
            if self.counter_for_blinking > 0:
                self.counter_for_blinking -= 1
                self.width = WINDOW_WIDTH * 2
            else:
                self.width = 0
                self.counter_for_blinking = 3
            self.last_change_time = current_time
        self.bh = pygame.transform.scale(self.bh_og, (self.width, WINDOW_HEIGHT))
        self.screen.blit(self.bh, (0, 0))

        if self.black_hole_x > (WINDOW_WIDTH * 2) + 200:
            black_hole_bullet.active = False
            self.black_hole_x = 0
            self.black_hole_y = 0

    def handle_gameplay(self, char):
        keys = pygame.key.get_pressed()
        mouse_buttons = pygame.mouse.get_pressed()

        if self.char_for_specific_ability == "wizard":
            self.arrow = self.ffirre
        elif self.char_for_specific_ability == "witch":
            self.arrow = self.fire
        elif self.char_for_specific_ability == "ox":
            self.arrow = self.axe
        elif self.char_for_specific_ability == "archer" or self.char_for_specific_ability == "crow":
            self.arrow = self.kunai
        elif self.char_for_specific_ability == "samurai":
            self.arrow = self.spine
        elif self.char_for_specific_ability == "samurai leader":
            self.arrow = self.dart
        elif self.char_for_specific_ability == "werewolf":
            self.arrow = self.claw
        elif self.char_for_specific_ability == "knight":
            self.arrow = self.arrow2

        char.collisions(self.arrow, self.map_blocks)
        char.update_powerups()

        if not self.taunt_active():
            self._update_environment_hazards(char)

            if self._is_player_frozen(char):
                return


            self._apply_movement_input(char, keys)

            self._handle_attack_input(char, keys, mouse_buttons)

            # Horizontal movement
            self._move_player_and_camera(char)

            if self._handle_player_death(char, keys):
                return

            # Draw borders
            self._check_bounds_traps_and_gifts(char, keys)

            # May I GO?  Levels 1-6 open the portal once every enemy is dead,
            # level 7 once the boss is dead.
            self._update_portals(char, keys)

            # Draw powerups
            self._draw_powerups()

            self._resolve_player_enemy_contact(char)

            self._update_enemy_projectiles(char)

            self._remove_dead_enemies_and_spawn_waves()


            self._resolve_flame_arrow_clashes()

            self._use_powerups(char, keys)

            self._draw_enemies(char)

            self._update_player_animation_and_draw(char)
        else:

            if self.taunt_active():
                font_boss = pygame.font.SysFont("arial", 35)
                wrapped_lines = self.wrap_text(self.boss_taunt_text, font_medium, WINDOW_WIDTH - 100)
                # Fixed box position and size
                box_x = 20
                box_y = 400
                box_width = WINDOW_WIDTH
                box_height = 300
                # Draw the box background (full width)
                self.screen.blit(pygame.transform.scale(self.box, (box_width, box_height)), (box_x, box_y))
                # Draw the taunt text lines
                y_start = box_y + 70
                for i, line in enumerate(wrapped_lines):
                    taunt_surface = font_boss.render(line, True, (255, 255, 255))
                    x = box_x + 90
                    y = y_start + i * (font_boss.get_height() + 5)
                    self.screen.blit(taunt_surface, (x, y))

        if char.rect.y < 350:
            if self.arrow.status:
                self.arrow.draw(self.screen, self.camera_x, self.camera_y)
            char.draw(self.screen, self.camera_x, self.camera_y)

        for enemy in self.enemies:
            if enemy.rect.y < 350:
                enemy.draw(self.screen, self.camera_x, self.camera_y)

    def _update_environment_hazards(self, char):
        """Apply black-hole and lava effects."""
        self._handle_black_hole(char)

        for enemy in self.enemies:
            if isinstance(enemy, BossFight) and getattr(enemy, "lava_rects", []):
                for lava_rect in enemy.lava_rects:
                    if char.rect.colliderect(lava_rect):
                        if not char.shield_on:
                            char.health -= 3

    def _is_player_frozen(self, char):
        """Hold a frozen player in place. Returns True while frozen."""
        if char.is_frozen:
            if pygame.time.get_ticks() - getattr(char, "freeze_timer", 0) >= 1000:
                char.is_frozen = False
            else:
                char.change_x = 0
                char.change_y = 0
                return True
        return False

    def _apply_movement_input(self, char, keys):
        """Move, jump and fall according to the pressed keys."""
        move_speed = self._character_stat(
            self.char_for_specific_ability, "story_speed", 8
        )
        if keys[pygame.K_a]:
            char.change_x = -move_speed * getattr(char, "speed_boost", 1.0)
            char.facing_right_to_left = True
        if keys[pygame.K_d]:
            char.change_x = move_speed * getattr(char, "speed_boost", 1.0)
            char.facing_right_to_left = False

        if keys[pygame.K_a] or keys[pygame.K_d]: #and char.on_ground:
            if not self.move_sound_playing:
                self.sound_move.play(-1)  # Loop while holding A or D
                self.move_sound_playing = True
        else:
            if self.move_sound_playing:
                self.sound_move.stop()
                self.move_sound_playing = False

        if not keys[pygame.K_d] and not keys[pygame.K_a]:
            char.change_x = 0


        if keys[pygame.K_SPACE]:
            if char.on_ground and not self.jump_sound_playing:
                self.sound_jump.play()
                self.jump_sound_playing = True
            if char.on_ground:
                jump_velocity = self._character_stat(
                    self.char_for_specific_ability, "jump", 10
                )
                char.change_y = -jump_velocity * getattr(char, "jump_boost", 1.0)
                char.on_ground = False
            char.jump_pressed = True
        else:
            self.jump_sound_playing = False
            char.jump_pressed = False

        if keys[pygame.K_s] and not char.on_ground:
            char.change_y += self.gravity*2

        # Gravity
        if char.change_y < 10:
            char.change_y += self.gravity

    def _handle_attack_input(self, char, keys, mouse_buttons):
        """Fire arrows and use the character's attack ability."""
        if (keys[pygame.K_w] or mouse_buttons[0]) and not self.arrow.status and not char.aiming:
            self.arrow.status = True
            char.aiming = True
            if self.char_for_specific_ability == "wizard":
                if not self.fire_aim_sound_playing:
                    self.sound_arrow.play()
                    self.fire_aim_sound_playing = True
                self.arrow.change_x = -15 if self.arrow.facing_right_to_left else 15
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y
            elif self.char_for_specific_ability == "witch":
                if not self.fire_aim_sound_playing:
                    self.sound_arrow.play()
                    self.fire_aim_sound_playing = True
                self.arrow.change_x = -15 if self.arrow.facing_right_to_left else 15
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y
            elif self.char_for_specific_ability == "ox":
                if not self.arrow_sound_playing:
                    self.sound_arrow.play()
                    self.arrow_sound_playing = True
                self.arrow.change_x = -10 if self.arrow.facing_right_to_left else 10
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y + 5
            elif self.char_for_specific_ability == "archer" or self.char_for_specific_ability == "crow":
                if not self.arrow_sound_playing:
                    self.sound_arrow.play()
                    self.arrow_sound_playing = True
                self.arrow.change_x = -13 if self.arrow.facing_right_to_left else 13
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y + 10
            elif self.char_for_specific_ability == "samurai":
                if not self.arrow_sound_playing:
                    self.sound_arrow.play()
                    self.arrow_sound_playing = True
                self.arrow.change_x = -12 if self.arrow.facing_right_to_left else 12
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y + 17
            elif self.char_for_specific_ability == "samurai leader":
                if not self.arrow_sound_playing:
                    self.sound_arrow.play()
                    self.arrow_sound_playing = True
                self.arrow.change_x = -17 if self.arrow.facing_right_to_left else 17
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y + 30
            elif self.char_for_specific_ability == "werewolf":
                if not self.wolf_aim_sound_playing:
                    self.sound_wolf_aim.play()
                    self.wolf_aim_sound_playing = True
                self.arrow.change_x = -15 if self.arrow.facing_right_to_left else 15
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y + 17
            elif self.char_for_specific_ability == "knight":
                if not self.arrow_sound_playing:
                    self.sound_arrow.play()
                    self.arrow_sound_playing = True
                self.arrow.change_x = -13 if self.arrow.facing_right_to_left else 13
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y + 15
            else:
                self.arrow.change_x = -15 if self.arrow.facing_right_to_left else 15
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y

        elif (not keys[pygame.K_w] and not mouse_buttons[0]):
            char.aiming = False
            if self.arrow_sound_playing:
                self.sound_arrow.stop()
                self.arrow_sound_playing = False
            if self.fire_aim_sound_playing:
                self.sound_fire_aim.stop()
                self.fire_aim_sound_playing = False
            if self.wolf_aim_sound_playing:
                self.sound_wolf_aim.stop()
                self.wolf_aim_sound_playing = False

    def _move_player_and_camera(self, char):
        """Apply movement, resolve collisions and scroll the camera."""
        char.rect.x += char.change_x
        char.check_horizontal_collisions(self.map_blocks)

        # Vertical movement
        char.rect.y += char.change_y
        char.on_ground = False  # Reset grounded state each frame
        char.check_vertical_collisions(self.map_blocks)

        if self.tile_surfaces:
            map_pixel_width = max([pos[0] for _, pos in self.tile_surfaces]) + TILE_SIZE
            #map_pixel_height = max([pos[1] for _, pos in self.tile_surfaces]) + TILE_SIZE
        else:
            map_pixel_width = WINDOW_WIDTH
            #map_pixel_height = WINDOW_HEIGHT

        self.camera_x = max(0, min(char.rect.centerx - WINDOW_WIDTH // 2, map_pixel_width - WINDOW_WIDTH))
        #self.camera_y = max(0, min(char.rect.centery - WINDOW_HEIGHT // 2, map_pixel_height - WINDOW_HEIGHT))
        self.camera_y = 0

        if self.arrow.status:
            self.arrow.rect.x += self.arrow.change_x
            if not (self.camera_x < self.arrow.rect.x < self.camera_x + WINDOW_WIDTH):
                self.arrow.status = False
        else:
            self.arrow.rect.x = char.rect.x - 15 + (4 if char.facing_right_to_left else 28)
            self.arrow.rect.y = char.rect.y + 15
            self.arrow.facing_right_to_left = char.facing_right_to_left


        if char.rect.x < 0:
            char.rect.x = 0
            char.change_x = 0

    def _handle_player_death(self, char, keys):
        """Handle falling out of the map or dying. Returns True if the frame is over."""
        if char.rect.y >= 700 or char.health <= 0:
            if char.rect.y >= 700 and char.rect.y <= 800:
                if not self.fall_sound_playing:
                    self.sound_fall.play()
                    self.fall_sound_playing = True
            else:
                self.fall_sound_playing = False

            if not self.game_over_shown:
                if char.health <= 0:
                    if char.current_animation != "dead":
                        char.animator.play("dead")
                        char.current_animation = "dead"
                        self.death_time = None
                    anim = char.animator.animations["dead"]
                    if anim.index == len(anim.frames) - 1:
                        if self.death_time is None:
                            self.death_time = pygame.time.get_ticks()
                        if pygame.time.get_ticks() - self.death_time >= anim.frame_duration:
                            self.game_over_shown = True
                else:
                    self.game_over_shown = True

            if self.game_over_shown:
                self.screen.blit(self.game_over_image, (0, 0))
                self.enemy_projectiles = []
                char.rect.y = 1000
                for enemy in self.enemies:
                    enemy.rect.y = 1000
                if self.powerups:
                    for powerup in self.powerups:
                        if powerup.active:
                            powerup.rect.y = 1000
                if keys[pygame.K_r]:
                    char.rect.x = 100
                    char.rect.y = 560
                    char.change_y = 0
                    char.on_ground = True
                    self.map_ready = False
                    char.health = char.max_health
                    self.black_hole_active = False
                    self.black_hole_x = 0
                    self.black_hole_y = 0
                    self.portal_cooldown = FPS * 5
                    self.last_change_time = time.time()
                    self.change_blinking = 1
                    char.holder = 0
                    self.width = WINDOW_WIDTH
                    self.counter_for_blinking = 3
                    self.death_time = None
                    self.game_over_shown = False
                elif keys[pygame.K_e]:
                    char.health = char.max_health
                    self.reset_to_menu()
                    self.black_hole_active = False
                    self.black_hole_x = 0
                    self.black_hole_y = 0
                    char.holder = 0
                    self.death_time = None
                    self.game_over_shown = False
                elif keys[pygame.K_p]:
                    if self.current_level > 1:
                        char.rect.x = 100
                        char.rect.y = 560
                        char.change_y = 0
                        char.holder = 0
                        char.on_ground = True
                        self.map_ready = False
                        char.health = char.max_health
                        self.black_hole_active = False
                        self.black_hole_x = 0
                        self.black_hole_y = 0
                        self.portal_cooldown = FPS * 5
                        self.last_change_time = time.time()
                        self.change_blinking = 1
                        self.width = WINDOW_WIDTH
                        self.counter_for_blinking = 3
                        self.death_time = None
                        self.game_over_shown = False
                        self.current_level -= 1
                    else:
                        char.health = char.max_health
                        self.reset_to_menu()
                        self.black_hole_active = False
                        self.black_hole_x = 0
                        self.black_hole_y = 0
                        char.holder = 0
                        self.death_time = None
                        self.game_over_shown = False
                self.may_i_go = False
                return True
        return False

    def _check_bounds_traps_and_gifts(self, char, keys):
        """Clamp the player to the map and handle traps and gifts."""
        if char.rect.x < 0:
            char.rect.x = 0
            char.change_x = 0
        elif char.rect.x > 1200 + WINDOW_WIDTH:
            char.rect.x = 1200 + WINDOW_WIDTH
            char.change_x = 0

        # Trap
        for trap in self.trap:
            if char.rect.colliderect(trap.rect):
                char.health -= 1

        # Gifts
        for gift in self.gift:
            if char.rect.colliderect(gift.rect) and keys[pygame.K_g]:
                x = random.randint(1,3)
                if x == 1:
                    char.health -= 1000
                    self.reset_to_menu()
                elif x == 2 and char.health <= char.max_health*2:
                    char.health = char.max_health * 2
                    char.holder = char.max_health + 200
                else:
                    pass
                self.gift.remove(gift)

    def _update_portals(self, char, keys):
        """Open portals when a level is cleared and move between levels."""
        for level_number, map_state in enumerate(MAP_STATES, start=1):
            if self.state != map_state and self.current_level != level_number:
                continue
            if level_number < len(MAP_STATES):
                if not self.building_map and not self.enemies:
                    self.bliting_portals()
            else:
                boss = next((e for e in self.enemies if isinstance(e, BossFight)), None)
                if boss and boss.health <= 0:
                    self.bliting_portals()
            break

        #Going to next/prev level
        if char.rect.colliderect(self.next_portal) and self.may_i_go:
            char.rect.x = 100
            char.rect.y = 560
            if self.current_level < 7:
                if self.current_level == 0:
                    self.current_level = 1
                self.current_level += 1
                self.map_ready = False
                self.portal_cooldown = FPS * 5
            else:
                self.current_level == 1
                self.screen.blit(self.win_img, (0, 0))
                char.rect.y = 1000
                for enemy in self.enemies:
                    enemy.rect.y = 1000
                if self.powerups:
                    for powerup in self.powerups:
                        if powerup.active:
                            powerup.rect.y = 1000
                if keys[pygame.K_r]:
                    char.rect.x = 100
                    char.rect.y = 560
                    self.current_level = 1
                    self.map_ready = False
                    self.portal_cooldown = FPS * 5
                    char.health = char.max_health
                    char.holder = 0
                    self.black_hole_active = False
                    self.black_hole_x = 0
                    self.black_hole_y = 0
                    self.last_change_time = time.time()
                    self.change_blinking = 1
                    self.width = WINDOW_WIDTH
                    self.counter_for_blinking = 3
                elif keys[pygame.K_e]:
                    self.reset_to_menu()
                    char.health = char.max_health
                    self.black_hole_active = False
                    self.black_hole_x = 0
                    self.black_hole_y = 0
                    char.holder = 0
                    self.map_ready = False
                self.may_i_go = False

        if char.rect.colliderect(self.prev_portal) and self.may_i_go:
            char.rect.x = 100
            char.rect.y = 560
            if self.current_level == 1 or self.current_level == 0 or self.current_level == -1:
                self.current_level = -1
                self.reset_to_menu()
            else:
                self.current_level -= 1
                self.map_ready = False
                self.portal_cooldown = FPS * 5
            self.may_i_go = False

    def _draw_powerups(self):
        """Draw the active power-ups."""
        if self.powerups:
            for powerup in self.powerups:
                if powerup.active:
                    self.screen.blit(powerup.image, (powerup.rect.x - int(self.camera_x), powerup.rect.y - int(self.camera_y)))

    def _resolve_player_enemy_contact(self, char):
        """Resolve arrow and melee contact between the player and enemies."""
        for enemy in self.enemies:
            if (self.arrow.status and self.arrow.rect.colliderect(enemy.rect)) or (char.rect.colliderect(enemy.rect) and (char.current_animation == "melee" or char.current_animation == "range" or char.current_animation == "combo")):
                if self.arrow.rect.colliderect(enemy.rect):
                    self.arrow.status = False
                if self.char_for_specific_ability == "wizard":
                    if char.current_animation == "range":
                        enemy.health -= 5
                    enemy.health -= 10 * getattr(char, "damage_booster", 1.0)
                elif self.char_for_specific_ability == "witch":
                    enemy.health -= 10 * getattr(char, "damage_booster", 1.0)
                elif self.char_for_specific_ability == "knight":
                    enemy.health -= 10 * getattr(char, "damage_booster", 1.0)
                elif self.char_for_specific_ability == "ox":
                    enemy.health -= 15 * getattr(char, "damage_booster", 1.0)
                elif self.char_for_specific_ability == "archer":
                    enemy.health -= 8 * getattr(char, "damage_booster", 1.0)
                elif self.char_for_specific_ability == "samurai":
                    enemy.health -= 12 * getattr(char, "damage_booster", 1.0)
                elif self.char_for_specific_ability == "samurai leader":
                    enemy.health -= 11 * getattr(char, "damage_booster", 1.0)
                elif self.char_for_specific_ability == "werewolf":
                    enemy.health -= 15 * getattr(char, "damage_booster", 1.0)
                elif self.char_for_specific_ability == "crow":
                    enemy.health -= 10 * getattr(char, "damage_booster", 1.0)
                else:
                    enemy.health -= 10 * getattr(char, "damage_booster", 1.0)
                if enemy.health <= 0:
                    self.enemies.remove(enemy)
                    if char.health + 5 <= char.max_health:
                        # Heal character if health is below max
                        char.health += 5

    def _update_enemy_projectiles(self, char):
        """Update, draw and apply enemy projectiles."""
        for bullet in self.enemy_projectiles:
            bullet.update()
        self.enemy_projectiles = [b for b in self.enemy_projectiles if b.active]

        for bullet in self.enemy_projectiles:
            self.screen.blit(bullet.image, (bullet.rect.x - self.camera_x, bullet.rect.y - self.camera_y))

        for bullet in self.enemy_projectiles:
            if bullet.active and bullet.rect.colliderect(char.rect):
                if char.current_animation == "defend" and not char.shield_on:
                    char.health -= bullet.damage // 2
                elif not char.shield_on:
                    char.health -= bullet.damage
                    if not self.fire_aim_sound_playing:
                        load_music(SOUNDS_DIR / 'fire_aim.wav')
                        pygame.mixer.music.set_volume(0.3)
                        pygame.mixer.music.play(0, start=2.0)  # Play from 2 seconds
                    if bullet.freeze:
                        if not self.ice_sound_playing:
                            self.sound_ice.play()
                        char.is_frozen = True
                        char.freeze_timer = pygame.time.get_ticks()
                if char.health > 0:
                    char.hurt = True
                bullet.active = False

    def _remove_dead_enemies_and_spawn_waves(self):
        """Remove dead enemies, start the black hole and spawn boss waves."""
        for enemy in list(self.enemies):
            if isinstance(enemy, BossFight) and enemy.health <= 0:
                self.black_hole_active = True
                self.black_hole_x = 0
                self.black_hole_y = 0
                self.enemies.remove(enemy)
            elif enemy.health <= 0:
                self.enemies.remove(enemy)
            elif isinstance(enemy, BossFight):
                self._spawn_boss_wave(enemy)

    def _resolve_flame_arrow_clashes(self):
        """Let arrows cancel flames, then draw the projectiles."""
        for bullet in self.enemy_projectiles:
            if bullet.type == "flame" and bullet.active and self.arrow.status and bullet.rect.colliderect(self.arrow.rect):
                bullet.active = False
                self.arrow.status = False

        for bullet in self.enemy_projectiles:
            self.screen.blit(bullet.image, (bullet.rect.x - self.camera_x, bullet.rect.y - self.camera_y))

    def _use_powerups(self, char, keys):
        """Let the player activate power-ups they stand on."""
        if self.powerups:
            for powerup in self.powerups:
                if powerup.active and char.rect.colliderect(powerup.rect) and keys[pygame.K_q]:
                    if powerup.type == "freeze":
                        for enemy in self.enemies:
                            enemy.freeze(duration=300)  # 5 seconds at 60 FPS
                    else:
                        char.activate_powerup(powerup.type)
                    powerup.active = False

    def _draw_enemies(self, char):
        """Draw lava and update and draw every enemy."""
        for enemy in self.enemies:
            if isinstance(enemy, BossFight):
                enemy.draw_lava(self.screen, self.camera_x, self.camera_y)

        for enemy in self.enemies:
            if isinstance(enemy, BossFight):
                enemy.update(self.char_for_specific_ability, char.health, char.max_health)
            else:
                enemy.update(z=char.current_animation)
            # Check collision with player
            enemy.draw(self.screen, self.camera_x, self.camera_y)
            if enemy.rect.colliderect(char.rect):
                if self.difficulty == "easy":
                    if char.shield_on:
                        char.health -= 0
                    elif char.current_animation == "defend":
                        char.health -= 0.25
                    elif char.current_animation == "melee" or char.current_animation == "range" or char.current_animation == "combo":
                        char.health -= 0.5
                    else:
                        char.health -= 1
                elif self.difficulty == "normal":
                    if char.shield_on:
                        char.health -= 0.25
                    elif char.current_animation == "defend":
                        char.health -= 0.5
                    elif char.current_animation == "melee" or char.current_animation == "range" or char.current_animation == "combo":
                        char.health -= 1
                    else:
                        char.health -= 2
                elif self.difficulty == "hard":
                    if char.shield_on:
                        char.health -= 0.5
                    elif char.current_animation == "defend":
                        char.health -= 0.75
                    elif char.current_animation == "melee" or char.current_animation == "range" or char.current_animation == "combo":
                        char.health -= 1.5
                    else:
                        char.health -= 2.5
                elif self.difficulty == "nightmare":
                    if char.shield_on:
                        char.health -= 0.25
                    elif char.current_animation == "defend":
                        char.health -= 0.5
                    elif char.current_animation == "melee" or char.current_animation == "range" or char.current_animation == "combo":
                        char.health -= 0.25
                    else:
                        char.health -= 0.5
                else:
                    if char.shield_on:
                        char.health -= 0.25
                    elif char.current_animation == "defend":
                        char.health -= 0.5
                    elif char.current_animation == "melee" or char.current_animation == "range" or char.current_animation == "combo":
                        char.health -= 1
                    else:
                        char.health -= 2

    def _update_player_animation_and_draw(self, char):
        """Advance the player's animation and draw the player."""
        dt = self.clock.tick(FPS)  # dt in milliseconds per frame
        char.update_animation_state(self.arrow.status)
        char.animator.update(dt)
        char.update_freeze()
        if self.arrow.status:
            self.arrow.draw(self.screen, self.camera_x, self.camera_y)
        char.draw(self.screen, self.camera_x, self.camera_y)

    def handle_gameplay_for_tutorial(self, char):
        keys = pygame.key.get_pressed()
        mouse_buttons = pygame.mouse.get_pressed()

        self._tutorial_prepare_arrow_and_powerups(char)

        self._tutorial_movement_input(char, keys)

        # Trap
        self._tutorial_traps_and_gifts(char, keys)

        self._tutorial_attack_input(char, keys, mouse_buttons)

        # Horizontal movement
        self._tutorial_move_player_and_camera(char)

        self._tutorial_clamp_and_draw_powerups(char, keys)

        if self._tutorial_handle_player_death(char, keys):
            return

        # Draw borders
        self._tutorial_bounds_and_powerups(char)


        self._tutorial_animate_and_draw_player(char)

    def _tutorial_prepare_arrow_and_powerups(self, char):
        """Update the wizard's arrow and the player's power-ups."""
        if self.char_for_specific_ability == "wizard":
            self.arrow = self.ffirre
        elif self.char_for_specific_ability == "witch":
            self.arrow = self.fire
        elif self.char_for_specific_ability == "ox":
            self.arrow = self.axe
        elif self.char_for_specific_ability == "archer" or self.char_for_specific_ability == "crow":
            self.arrow = self.kunai
        elif self.char_for_specific_ability == "samurai":
            self.arrow = self.spine
        elif self.char_for_specific_ability == "samurai leader":
            self.arrow = self.dart
        elif self.char_for_specific_ability == "werewolf":
            self.arrow = self.claw
        elif self.char_for_specific_ability == "knight":
            self.arrow = self.arrow2

        char.collisions(self.arrow, self.map_blocks)
        char.update_powerups()

    def _tutorial_movement_input(self, char, keys):
        """Move, jump and fall according to the pressed keys."""
        move_speed = self._character_stat(
            self.char_for_specific_ability, "story_speed", 8
        )
        if keys[pygame.K_a]:
            char.change_x = -move_speed * getattr(char, "speed_boost", 1.0)
            char.facing_right_to_left = True
        elif keys[pygame.K_d]:
            char.change_x = move_speed * getattr(char, "speed_boost", 1.0)
            char.facing_right_to_left = False
        else:
            char.change_x = 0

        if keys[pygame.K_SPACE]:
            if char.on_ground:
                jump_velocity = self._character_stat(
                    self.char_for_specific_ability, "jump", 10
                )
                char.change_y = -jump_velocity * getattr(char, "jump_boost", 1.0)
                char.on_ground = False
            char.jump_pressed = True
        else:
            char.jump_pressed = False

        if keys[pygame.K_s] and not char.on_ground:
            char.change_y += self.gravity*2
        # Gravity
        if char.change_y < 10:
            char.change_y += self.gravity

    def _tutorial_traps_and_gifts(self, char, keys):
        """Handle traps and gifts."""
        for trap in self.trap:
            if char.rect.colliderect(trap.rect):
                char.health -= 1

        # Gifts
        for gift in self.gift:
            if char.rect.colliderect(gift.rect) and keys[pygame.K_g]:
                x = random.randint(1,3)
                if x == 1:
                    char.health -= 1000
                    self.reset_to_menu()
                elif x == 2 and char.health <= char.max_health*2:
                    char.health = char.max_health * 2
                    char.holder = char.max_health + 200
                else:
                    pass
                self.gift.remove(gift)

    def _tutorial_attack_input(self, char, keys, mouse_buttons):
        """Fire arrows and use the character's attack ability."""
        if (keys[pygame.K_w] or mouse_buttons[0]) and not self.arrow.status and not char.aiming:
            self.arrow.status = True
            char.aiming = True
            if self.char_for_specific_ability == "wizard":
                self.arrow.change_x = -15 if self.arrow.facing_right_to_left else 15
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y
            elif self.char_for_specific_ability == "witch":
                self.arrow.change_x = -15 if self.arrow.facing_right_to_left else 15
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y
            elif self.char_for_specific_ability == "ox":
                self.arrow.change_x = -10 if self.arrow.facing_right_to_left else 10
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y + 5
            elif self.char_for_specific_ability == "archer" or self.char_for_specific_ability == "crow":
                self.arrow.change_x = -13 if self.arrow.facing_right_to_left else 13
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y + 10
            elif self.char_for_specific_ability == "samurai":
                self.arrow.change_x = -12 if self.arrow.facing_right_to_left else 12
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y + 17
            elif self.char_for_specific_ability == "samurai leader":
                self.arrow.change_x = -17 if self.arrow.facing_right_to_left else 17
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y + 30
            elif self.char_for_specific_ability == "werewolf":
                self.arrow.change_x = -15 if self.arrow.facing_right_to_left else 15
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y + 17
            elif self.char_for_specific_ability == "knight":
                self.arrow.change_x = -13 if self.arrow.facing_right_to_left else 13
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y + 15
            else:
                self.arrow.change_x = -15 if self.arrow.facing_right_to_left else 15
                self.arrow.rect.x = char.rect.x
                self.arrow.rect.y = char.rect.y

        elif (not keys[pygame.K_w] and not mouse_buttons[0]):
            char.aiming = False

    def _tutorial_move_player_and_camera(self, char):
        """Apply movement, resolve collisions and scroll the camera."""
        char.rect.x += char.change_x
        char.check_horizontal_collisions(self.map_blocks)

        # Vertical movement
        char.rect.y += char.change_y
        char.on_ground = False  # Reset grounded state each frame
        char.check_vertical_collisions(self.map_blocks)

        if self.tile_surfaces:
            map_pixel_width = max([pos[0] for _, pos in self.tile_surfaces]) + TILE_SIZE
            #map_pixel_height = max([pos[1] for _, pos in self.tile_surfaces]) + TILE_SIZE
        else:
            map_pixel_width = WINDOW_WIDTH
            #map_pixel_height = WINDOW_HEIGHT
        self.camera_x = max(0, min(char.rect.centerx - WINDOW_WIDTH // 2, map_pixel_width - WINDOW_WIDTH))
        #self.camera_y = max(0, min(char.rect.centery - WINDOW_HEIGHT // 2, map_pixel_height - WINDOW_HEIGHT))
        self.camera_y = 0

        if self.arrow.status:
            self.arrow.rect.x += self.arrow.change_x
            if not (self.camera_x < self.arrow.rect.x < self.camera_x + WINDOW_WIDTH):
                self.arrow.status = False
        else:
            self.arrow.rect.x = char.rect.x - 15 + (4 if char.facing_right_to_left else 28)
            self.arrow.rect.y = char.rect.y + 15
            self.arrow.facing_right_to_left = char.facing_right_to_left

    def _tutorial_clamp_and_draw_powerups(self, char, keys):
        """Keep the player on the map and draw power-ups."""
        if char.rect.x < 0:
            char.rect.x = 0
            char.change_x = 0

        if self.powerups:
            for powerup in self.powerups:
                if powerup.active and char.rect.colliderect(powerup.rect) and keys[pygame.K_q]:
                    if powerup.type == "freeze":
                        for enemy in self.enemies:
                            enemy.freeze(duration=300)  # 5 seconds at 60 FPS
                    else:
                        char.activate_powerup(powerup.type)
                    powerup.active = False

    def _tutorial_handle_player_death(self, char, keys):
        """Handle falling out of the map or dying. Returns True if the frame is over."""
        if char.rect.y >= 700 or char.health <= 0:
            if not self.game_over_shown:
                if char.health <= 0:
                    if char.current_animation != "dead":
                        char.animator.play("dead")
                        char.current_animation = "dead"
                        self.death_time = None
                    anim = char.animator.animations["dead"]
                    if anim.index == len(anim.frames) - 1:
                        if self.death_time is None:
                            self.death_time = pygame.time.get_ticks()
                        if pygame.time.get_ticks() - self.death_time >= anim.frame_duration:
                            self.game_over_shown = True
                else:
                    self.game_over_shown = True
            if self.game_over_shown:
                self.screen.blit(self.tutorial_game, (0, 0))
                self.enemy_projectiles = []
                char.rect.y = 1000
                for enemy in self.enemies:
                    enemy.rect.y = 1000
                if self.powerups:
                    for powerup in self.powerups:
                        if powerup.active:
                            powerup.rect.y = 1000
                if keys[pygame.K_r]:
                    char.rect.x = 100
                    char.rect.y = 560
                    char.change_y = 0
                    char.on_ground = True
                    self.map_ready = False
                    char.health = char.max_health
                    self.black_hole_active = False
                    self.black_hole_x = 0
                    self.black_hole_y = 0
                    self.portal_cooldown = FPS * 5
                    self.last_change_time = time.time()
                    self.change_blinking = 1
                    char.holder = 0
                    self.width = WINDOW_WIDTH
                    self.counter_for_blinking = 3
                    self.death_time = None
                    self.game_over_shown = False
                elif keys[pygame.K_e]:
                    char.health = char.max_health
                    self.reset_to_menu()
                    self.black_hole_active = False
                    self.black_hole_x = 0
                    self.black_hole_y = 0
                    char.holder = 0
                    self.death_time = None
                    self.game_over_shown = False
                return True
        return False

    def _tutorial_bounds_and_powerups(self, char):
        """Clamp the player to the map and let them use power-ups."""
        if char.rect.x < 0:
            char.rect.x = 0
            char.change_x = 0
        elif char.rect.x > 1200 + WINDOW_WIDTH:
            char.rect.x = 1200 + WINDOW_WIDTH
            char.change_x = 0

        # Draw powerups
        if self.powerups:
            for powerup in self.powerups:
                if powerup.active:
                    self.screen.blit(powerup.image, (powerup.rect.x - int(self.camera_x), powerup.rect.y - int(self.camera_y)))

    def _tutorial_animate_and_draw_player(self, char):
        """Advance the player's animation and draw the player."""
        dt = self.clock.tick(FPS)  # dt in milliseconds per frame
        char.update_animation_state(self.arrow.status)
        char.animator.update(dt)
        char.update_freeze()
        if self.arrow.status:
            self.arrow.draw(self.screen, self.camera_x, self.camera_y)
        char.draw(self.screen, self.camera_x, self.camera_y)

    def handle_tutorial(self, x):
        if not self.tutorial_character_selected:
            # Show character selection with tutorial instructions
            if x == "wizard":
                self.selected_character = self.char_1_img
                self.char = Player(self.selected_character, 60, 540, 100, 100, "wizard", game=self)
            elif x == "witch":
                self.selected_character = self.char_2_img
                self.char = Player(self.selected_character, 60, 540, 100, 100, "witch", game=self)
            elif x == "knight":
                self.selected_character = self.char_3_img
                self.char = Player(self.selected_character, 60, 540, 100, 100, "knight", game=self)
            elif x == "ox":
                self.selected_character = self.char_4_img
                self.char = Player(self.selected_character, 60, 540, 100, 100, "ox", game=self)
            elif x == "archer":
                self.selected_character = self.char_5_img
                self.char = Player(self.selected_character, 60, 540, 100, 100, "archer", game=self)
            elif x == "samurai":
                self.selected_character = self.char_6_img
                self.char = Player(self.selected_character, 60, 540, 100, 100, "samurai", game=self)
            elif x == "samurai leader":
                self.selected_character = self.char_7_img
                self.char = Player(self.selected_character, 60, 540, 100, 100, "samurai leader", game=self)
            elif x == "werewolf":
                self.selected_character = self.char_9_img
                self.char = Player(self.selected_character, 60, 540, 100, 100, "werewolf", game=self)
            elif x == "crow":
                self.selected_character = self.char_8_img
                self.char = Player(self.selected_character, 60, 540, 100, 100, "crow", game=self)
            self.handle_story_mode()
        elif not self.tutorial_map_selection:
            self.draw("choose_map")
        elif self.tutorial_character_selected and self.tutorial_map_selection:
            # Continue with normal tutorial gameplay
            if not hasattr(self, "char") or self.char is None:
                # Use the selected character and ability
                if self.char_for_specific_ability == "wizard":
                    self.selected_character = self.char_1_img
                elif self.char_for_specific_ability == "witch":
                    self.selected_character = self.char_2_img
                elif self.char_for_specific_ability == "knight":
                    self.selected_character = self.char_3_img
                elif self.char_for_specific_ability == "ox":
                    self.selected_character = self.char_4_img
                elif self.char_for_specific_ability == "archer":
                    self.selected_character = self.char_5_img
                elif self.char_for_specific_ability == "samurai":
                    self.selected_character = self.char_6_img
                elif self.char_for_specific_ability == "samurai leader":
                    self.selected_character = self.char_7_img
                elif self.char_for_specific_ability == "werewolf":
                    self.selected_character = self.char_9_img
                elif self.char_for_specific_ability == "crow":
                    self.selected_character = self.char_8_img
                self.char = Player(self.selected_character, 60, 560, 100, 100, self.char_for_specific_ability, game=self)
            if self.selected_map == "fifth_map" or self.selected_map == "fifth_map_a" or self.selected_map == "fifth_map_a":
                self.draw("tutorial_"+self.selected_map)
            else:
                self.draw(self.selected_map)
            # Draw map tiles
            # Draw map tiles with camera offset for scrolling
            for surf, pos in self.tile_surfaces:
                draw_x = pos[0] - int(self.camera_x)
                draw_y = pos[1] - int(self.camera_y)
                self.screen.blit(surf, (draw_x, draw_y))
            # Draw map blocks with camera offset
            for block in self.map_blocks:
                block.draw(self.screen, self.camera_x, self.camera_y)
            self.handle_gameplay_for_tutorial(self.char)  # Use the selected character

            # Show tutorial instructions based on phase
            if self.tutorial_phase == 0:
                tutorial_text = font_medium.render("TUTORIAL: Use A and D to move left/right", True, TEXT_COLOR)
            elif self.tutorial_phase == 1:
                tutorial_text = font_medium.render("TUTORIAL: Press SPACE to jump", True, TEXT_COLOR)
            elif self.tutorial_phase == 2:
                tutorial_text = font_medium.render("TUTORIAL: Press W or left click to shoot", True, TEXT_COLOR)
            elif self.tutorial_phase == 3:
                tutorial_text = font_medium.render("TUTORIAL: Press S to land faster", True, TEXT_COLOR)
            elif self.tutorial_phase == 4:
                tutorial_text = font_medium.render("TUTORIAL: Press Q to collect powerups", True, TEXT_COLOR)
            elif self.tutorial_phase == 5:
                tutorial_text = font_medium.render("TUTORIAL: Press F or right click to melee", True, TEXT_COLOR)
            elif self.tutorial_phase == 6:
                tutorial_text = font_medium.render("TUTORIAL: Press Left Shift or middle click to use your special ability (if you have it)", True, TEXT_COLOR)
            elif self.tutorial_phase == 7:
                tutorial_text = font_medium.render("FINISH", True, TEXT_COLOR)

            self.screen.blit(tutorial_text, (WINDOW_WIDTH//2 - tutorial_text.get_width()//2, 50))

    def handle_play(self):
        self.draw("play")

    def handle_difficulty(self):
        self.draw("Diff")

    def _build_character_selection_cards(self):
        labels = (("Hp", "hp"), ("Damage", "damage"), ("Speed", "speed"), ("Jump", "jump"))
        cards = []
        for character in CHARACTERS:
            image = pygame.transform.scale(
                getattr(self, character["image_key"]), (150, 150)
            )
            text = tuple(
                font_small.render(
                    f"{label}: {character['display_stats'][key]:g}", True, WHITE
                )
                for label, key in labels
            )
            cards.append((image, character["image_position"], text, character["stats_position"]))
        return tuple(cards)

    def _draw_character_selection(self):
        for image, image_position, text_surfaces, (stats_x, stats_y) in self.character_selection_cards:
            self.screen.blit(image, image_position)
            for index, text_surface in enumerate(text_surfaces):
                self.screen.blit(text_surface, (stats_x, stats_y + index * 30))

    def handle_story_mode(self):
        self.draw("story_mode")
        self._draw_character_selection()

    def handle_choose_map(self):
        self.draw("choose_map")


    def _spawn_boss_wave(self, boss):
        """Spawn the first reinforcement wave the boss has reached and not yet fired."""
        waves = BOSS_WAVES.get(self.difficulty, DEFAULT_BOSS_WAVES)
        for wave in waves:
            if (
                boss.health <= wave.health_threshold
                and wave.wave_id not in self.boss_spawn_triggered
            ):
                for spawn in wave.spawns:
                    self.enemies.extend(self._create_wave_enemies(spawn, boss))
                self.boss_spawn_triggered.add(wave.wave_id)
                return

    def _create_wave_enemies(self, spawn, boss):
        """Build the enemies described by one boss-wave spawn entry."""
        common = (self.map_blocks, self.selected_character, self)
        if spawn.kind == "weak":
            return [WeakShooter(
                self.og, spawn.x, spawn.y, 60, 60, *common,
                patrol_left=spawn.patrol_left, patrol_right=spawn.patrol_right,
                diff=self.difficulty,
            )]
        if spawn.kind == "freezing":
            return [FreezingShooter(
                self.queen, spawn.x, spawn.y, 60, 80, *common,
                spawn.patrol_left, spawn.patrol_right, diff=self.difficulty,
            )]
        if spawn.kind == "dasher":
            return [StrongDasher(
                self.enemy_5_img, 1860, 60, 120, 120, *common, diff=self.difficulty,
            )]
        if spawn.kind == "bombs":
            return [
                ChasingBomb(
                    self.ghost, random.randint(500, 2500), random.randint(0, 600),
                    60, 60, self.selected_character,
                    diff=self.difficulty, game=self,
                )
                for _ in range(spawn.count)
            ]
        if spawn.kind == "boss_clone":
            return [BossFight(
                self.boss, boss.rect.centerx, boss.rect.centery, 120, 150,
                *common, **spawn.options,
            )]
        raise ValueError(f"Unknown boss wave spawn kind: {spawn.kind}")

    def bliting_portals(self):
        # Draw portals with camera offset
        self.may_i_go = True
        self.screen.blit(self.n_portal, (self.next_portal.x - self.camera_x, self.next_portal.y - self.camera_y))
        self.screen.blit(self.b_portal, (self.prev_portal.x - self.camera_x, self.prev_portal.y - self.camera_y))

    def handle_map(self, state, two_p=True):
        self.draw(state)

        if not two_p:
            # Static map render (for 1v1 maps)
            if self.static_map_surface is None:
                # Pre-render map to a static surface if not already done
                self.static_map_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
                for surf, pos in self.tile_surfaces:
                    self.static_map_surface.blit(surf, pos)
            self.screen.blit(self.static_map_surface, (0, 0))

        else:
            for img, pos in self.tile_surfaces:
                draw_x = pos[0] - int(self.camera_x)
                draw_y = pos[1] - int(self.camera_y)
                self.screen.blit(img, (draw_x, draw_y))

            if self.powerups:
                for powerup in self.powerups:
                    if powerup.active:
                        self.screen.blit(powerup.image, (powerup.rect.x - int(self.camera_x), powerup.rect.y - int(self.camera_y)))

        if two_p:
            for tile in self.moving_tiles:
                tile.update()
                tile.draw(self.screen, self.camera_x, self.camera_y)

            if self.portal_cooldown > 0:
                self.portal_cooldown -= 1

        #self.handle_gameplay()
        if not self.tutorial_character_selected:
            self.handle_gameplay(self.selected_character)

    def build_map(self, map_id, two=False, half=None, diff=None):
        map_config = MAPS_BY_ID.get(map_id)
        if map_config is None:
            raise ValueError(f"Unknown map id: {map_id}")

        if map_config["boss"]:
            self.boss_spawn_triggered = set()
        if map_config["finish_build"] != "never":
            self.building_map = True
        self.map_blocks.clear()
        self.tile_surfaces.clear()
        self.moving_tiles.clear()
        if map_config["clear_enemies"]:
            self.enemies = []
        if map_config.get("clear_traps"):
            self.trap.clear()
        if map_config.get("clear_gifts"):
            self.gift.clear()

        data_name = "level_data" if map_id == 1 else f"level_data_{map_id}"
        tile_count = map_config["tile_count"]
        for row_index, source_row in enumerate(getattr(self, data_name)):
            if half == "a":
                row = source_row[:32]
            elif half == "b":
                row = source_row[31:64]
            else:
                row = source_row[:66]

            for col_index, tile in enumerate(row):
                if tile < 0 or tile >= tile_count:
                    continue
                x = col_index * TILE_SIZE
                y = row_index * TILE_SIZE + 60
                x_offset, y_offset = map_config["tile_offsets"].get(tile, (0, 0))
                x += x_offset
                y += y_offset
                image = self.tile_images[tile]
                self.tile_surfaces.append((image, (x, y)))

                if tile in map_config["solid_tiles"]:
                    self.map_blocks.append(Block(image, x, y, TILE_SIZE, TILE_SIZE))
                if tile in map_config["trap_tiles"]:
                    self.trap.append(Block(image, x, y, TILE_SIZE, TILE_SIZE))
                if tile in map_config["gift_tiles"]:
                    self.gift.append(Block(image, x, y, TILE_SIZE, TILE_SIZE))

        if not two and map_config["enemy_order"] == "before":
            self._spawn_map_enemies(map_config, diff)

        self.powerups = pygame.sprite.Group()
        max_powerup_x = 1250 if two else 2450
        valid_tiles = [
            tile for tile in self.tile_surfaces
            if 0 <= tile[1][0] <= max_powerup_x
        ]
        has_powerup_tiles = len(valid_tiles) >= 5
        if has_powerup_tiles:
            chosen_tiles = random.sample(valid_tiles, map_config["powerup_count"])
            for _, position in chosen_tiles:
                kind = random.choice(list(self.powerup_images.keys()))
                image = self.powerup_images[kind]
                x = position[0] + image.get_width() // 2
                y = position[1] - image.get_height()
                self.powerups.add(PowerUp(x, y, image, kind))

            if two:
                self.static_map_surface = pygame.Surface(
                    (WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA
                )
                for image, position in self.tile_surfaces:
                    self.static_map_surface.blit(image, position)
            else:
                self.moving_tiles.append(
                    MovingTile(self.ice_tile_img, *map_config["moving_tile"])
                )
                self.map_blocks.append(self.moving_tiles[-1])

        if not two and map_config["enemy_order"] == "after":
            self._spawn_map_enemies(map_config, diff)

        finish_build = map_config["finish_build"]
        if finish_build == "always" or (
            finish_build == "with_powerups" and has_powerup_tiles
        ) or (finish_build == "solo" and not two):
            self.building_map = False

    def _spawn_map_enemies(self, map_config, diff):
        for spawn in map_config["enemy_spawns"]:
            kind = spawn[0]
            if kind == "weak":
                _, x, y, width, height, patrol_left, patrol_right = spawn
                enemy = WeakShooter(
                    self.og, x, y, width, height, self.map_blocks,
                    self.selected_character, self, patrol_left=patrol_left,
                    patrol_right=patrol_right, diff=diff,
                )
            elif kind == "bombs":
                _, count, min_x, max_x, min_y, max_y, width, height = spawn
                for _ in range(count):
                    enemy = ChasingBomb(
                        self.ghost, random.randint(min_x, max_x),
                        random.randint(min_y, max_y), width, height,
                        self.selected_character, diff=diff, game=self,
                    )
                    self.enemies.append(enemy)
                continue
            elif kind == "freeze":
                _, x, y, width, height, patrol_left, patrol_right = spawn
                enemy = FreezingShooter(
                    self.queen, x, y, width, height, self.map_blocks,
                    self.selected_character, self, patrol_left, patrol_right,
                    diff=diff,
                )
            elif kind == "dasher":
                _, x, y, width, height = spawn
                enemy = StrongDasher(
                    self.enemy_5_img, x, y, width, height, self.map_blocks,
                    self.selected_character, self, diff=diff,
                )
            elif kind == "boss":
                _, min_x, max_x, y, width, height = spawn
                enemy = BossFight(
                    self.boss, random.randint(min_x, max_x), y, width, height,
                    self.map_blocks, self.selected_character, self, diff=diff,
                )
            else:
                raise ValueError(f"Unknown enemy spawn type: {kind}")
            self.enemies.append(enemy)








    def load_map(self, filename):
        map_path = Path(filename)
        if not map_path.is_file():
            raise FileNotFoundError(f"Map file not found: {map_path}")

        world_data = []
        with map_path.open(newline="") as csvfile:
            reader = csv.reader(csvfile, delimiter=',')
            for row in reader:
                world_data.append([int(tile) for tile in row])
        return world_data

    def load_tile_images(self, tile_types, state):
        cache_state = state[:-2] if state.endswith(("_a", "_b")) else state
        map_config = MAPS_BY_STATE.get(cache_state)
        if map_config is None:
            raise ValueError(f"Unknown map state: {state}")

        cache_key = (cache_state, tile_types)
        if cache_key in self.tile_image_cache:
            self.tile_images = self.tile_image_cache[cache_key]
            return

        tile_sizes = map_config["tile_sizes"]
        tileset_dir = IMAGES_DIR / "LvlEditor" / map_config["tileset"] / "img"
        self.tile_images = []
        for tile_number in range(1, tile_types + 1):
            image_path = tileset_dir / f"Tile- ({tile_number}).png"
            image = load_image(image_path).convert_alpha()
            size = tile_sizes.get(tile_number, (TILE_SIZE, TILE_SIZE))
            self.tile_images.append(pygame.transform.scale(image, size))

        self.tile_image_cache[cache_key] = self.tile_images


    def show_loading_screen(self):
        clock = pygame.time.Clock()
        start_time = pygame.time.get_ticks()
        while pygame.time.get_ticks() - start_time < 2500:  # Show for 2.5 seconds
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    raise SystemExit
            self.screen.blit(self.loading_screen, (0, 0))
            # animated dots (...)
            elapsed = pygame.time.get_ticks() - start_time
            num_dots = (elapsed // 500) % 4 # The Lower 500 -> faster animation
            dots = "." * num_dots
            text = font_small.render(f"Loading{dots}", True, WHITE)
            self.screen.blit(text, (0, 0))
            pygame.display.flip()
            clock.tick(30)

    def _create_duel_projectile(self, character):
        projectiles = {
            "wizard": (self.char_fire_img, 60, 60),
            "witch": (self.char_fire_2_img, 60, 60),
            "ox": (self.axe_img, 30, 30),
            "archer": (self.kunai_img, 20, 20),
            "crow": (self.kunai_img, 20, 20),
            "samurai": (self.spine_img, 20, 20),
            "samurai leader": (self.dart_img, 15, 15),
            "werewolf": (self.claw_img, 30, 30),
            "knight": (self.arrow_image, 25, 25),
        }
        image, width, height = projectiles.get(
            character, (self.arrow_image, 25, 25)
        )
        return Arrow(image, 0, 0, width, height)

    def _launch_duel_projectile(self, projectile, player):
        sprite_left = player.rect.x - player.offset_x
        if player.facing_right_to_left and player.x == "knight":
            sprite_left -= 40
        sprite_top = player.rect.y - player.offset_y
        sprite_width = player.rect.width + player.offset_x * 2
        sprite_height = player.rect.height + player.offset_y
        projectile.facing_right_to_left = player.facing_right_to_left
        if player.facing_right_to_left:
            projectile.rect.right = sprite_left + 4
            projectile.change_x = -8
        else:
            projectile.rect.left = sprite_left + sprite_width - 4
            projectile.change_x = 8
        projectile.rect.centery = sprite_top + int(sprite_height * 0.45)
        projectile.status = True

    def _advance_duel_projectile(self, projectile):
        if not projectile.status:
            return
        projectile.rect.x += projectile.change_x
        if projectile.rect.right < 0 or projectile.rect.left > WINDOW_WIDTH:
            projectile.status = False

    def _handle_duel_powerups(self, keys):
        for powerup in self.powerups:
            if not powerup.active:
                continue
            if self.selected_character2.rect.colliderect(powerup.rect) and keys[pygame.K_q]:
                collector = self.selected_character2
                opponent = self.selected_character3
            elif self.selected_character3.rect.colliderect(powerup.rect) and keys[pygame.K_RALT]:
                collector = self.selected_character3
                opponent = self.selected_character2
            else:
                continue

            if powerup.type == "freeze":
                opponent.is_frozen = True
                opponent.freeze_timer = 180
            else:
                collector.activate_powerup(powerup.type)
            powerup.active = False

    def _damage_duel_player(self, attacker, target, damage):
        if target.shield_on or target.current_animation == "defend":
            return False
        target.health = max(0, target.health - damage)
        target.hurt = True
        return True

    def _apply_duel_melee(self, attacker, target):
        if attacker.current_animation not in ("melee", "combo") or attacker.melee_hit_applied:
            return

        reach = 58 if attacker.current_animation == "combo" else 42
        hitbox = pygame.Rect(0, 0, reach, max(30, int(attacker.rect.height * 0.7)))
        hitbox.centery = attacker.rect.centery
        if attacker.facing_right_to_left:
            hitbox.right = attacker.rect.left
        else:
            hitbox.left = attacker.rect.right

        if hitbox.colliderect(target.rect):
            self._damage_duel_player(
                attacker, target, attacker.damage * attacker.damage_booster
            )
            attacker.melee_hit_applied = True

    def _apply_duel_wizard_range(self, attacker, target):
        if (
            attacker.x != "wizard"
            or attacker.current_animation != "range"
            or attacker.range_hit_applied
        ):
            return

        hitbox = pygame.Rect(0, attacker.rect.top, 145, attacker.rect.height)
        if attacker.facing_right_to_left:
            hitbox.right = attacker.rect.left
        else:
            hitbox.left = attacker.rect.right
        if hitbox.colliderect(target.rect):
            self._damage_duel_player(
                attacker, target, attacker.damage * 0.75 * attacker.damage_booster
            )
            attacker.range_hit_applied = True

    def _draw_duel_game_over(self):
        self.screen.fill((0, 0, 0))
        game_over = font_large.render("Game Over", True, (255, 0, 0))
        if self.two_player_winner == 0:
            winner = font_medium.render("Draw!", True, (255, 0, 0))
        else:
            winner = font_medium.render(
                f"Player {self.two_player_winner} Won", True, (255, 0, 0)
            )
        text = font_small.render("Press R to return to the menu", True, (255, 0, 0))
        self.screen.blit(game_over, (WINDOW_WIDTH // 2 - game_over.get_width() // 2, 250))
        self.screen.blit(winner, (WINDOW_WIDTH // 2 - winner.get_width() // 2, 300))
        self.screen.blit(text, (WINDOW_WIDTH // 2 - text.get_width() // 2, 400))

    def handle_two_player_match(self, char1, char2, state, char_for_specific_ability1, char_for_specific_ability2):
        self.draw(state)
        if self.two_player_winner is not None:
            self._draw_duel_game_over()
            return

        if not self.map_ready or self.selected_character2 is None or self.selected_character3 is None:
            if len(state) < 3 or state[-2] != "_" or state[-1] not in ("a", "b"):
                raise ValueError(f"Unknown two-player map state: {state}")
            map_config = MAPS_BY_STATE.get(state[:-2])
            if map_config is None:
                raise ValueError(f"Unknown two-player map state: {state}")
            self.build_map(map_config["id"], True, state[-1])
            self.selected_character2 = Player(char1, -20, -35, 100, 100, char_for_specific_ability1)
            self.selected_character3 = Player(char2, 1180, -35, 100, 100, char_for_specific_ability2)
            self.selected_character2.facing_right_to_left = False
            self.selected_character3.facing_right_to_left = True
            self.duel_projectile1 = self._create_duel_projectile(char_for_specific_ability1)
            self.duel_projectile2 = self._create_duel_projectile(char_for_specific_ability2)
            self.two_player_winner = None
            self.map_ready = True


        # Update and draw map
        self._draw_duel_map()

        controls1, controls2, keys, projectile1, projectile2 = self._read_duel_controls()
        #self.selected_character2.collisions(self.arrow2, self.map_blocks, self.selected_character3)
        #self.selected_character3.collisions(self.arrow2, self.map_blocks, self.selected_character2)

        self._apply_duel_freeze()

        self._handle_duel_player1_input(char_for_specific_ability1, keys, projectile1)

        self._handle_duel_player2_input(char_for_specific_ability2, keys, projectile2)

        # Always apply gravity
        self._update_duel_physics()

        self._resolve_duel_powerups_and_projectiles(keys, projectile1, projectile2)

        self._update_duel_animation_and_melee(controls1, controls2, projectile1, projectile2)

        if self._check_duel_winner():
            return

        self._draw_duel_fighters_and_health(projectile1, projectile2)

    def _draw_duel_map(self):
        """Draw the pre-rendered map and its animated blocks."""
        if self.static_map_surface is not None:
            self.screen.blit(self.static_map_surface, (0, 0))
        else:
            for surf, pos in self.tile_surfaces:
                self.screen.blit(surf, pos)

        for block in self.map_blocks:
            block.draw(self.screen)

    def _read_duel_controls(self):
        """Read the keyboard and run per-frame collision and power-up updates for both fighters."""
        projectile1 = self.duel_projectile1
        projectile2 = self.duel_projectile2
        keys = pygame.key.get_pressed()
        controls1 = {
            "ability": keys[pygame.K_LSHIFT],
            "jump": keys[pygame.K_SPACE],
            "attack": keys[pygame.K_f],
            "aim": keys[pygame.K_w],
        }
        controls2 = {
            "ability": keys[pygame.K_RSHIFT],
            "jump": keys[pygame.K_UP],
            "attack": keys[pygame.K_SLASH],
            "aim": keys[pygame.K_RCTRL],
        }
        self.selected_character2.collisions(projectile1, self.map_blocks, self.selected_character3)
        self.selected_character3.collisions(projectile2, self.map_blocks, self.selected_character2)
        self.selected_character2.update_powerups()
        self.selected_character3.update_powerups()
        return controls1, controls2, keys, projectile1, projectile2

    def _apply_duel_freeze(self):
        """Stop frozen fighters from moving."""
        if self.selected_character2.is_frozen:
            self.selected_character2.change_x = 0
            self.selected_character2.change_y = 0
        if self.selected_character3.is_frozen:
            self.selected_character3.change_x = 0
            self.selected_character3.change_y = 0

    def _handle_duel_player1_input(self, char_for_specific_ability1, keys, projectile1):
        """Move, jump and shoot for player 1."""
        p1_speed = self._character_stat(char_for_specific_ability1, "duel_speed", 5)
        if keys[pygame.K_a]:
            self.selected_character2.change_x = -p1_speed * getattr(
                self.selected_character2, "speed_boost", 1.0
            )
            self.selected_character2.facing_right_to_left = True
        elif keys[pygame.K_d]:
            self.selected_character2.change_x = p1_speed * getattr(
                self.selected_character2, "speed_boost", 1.0
            )
            self.selected_character2.facing_right_to_left = False
        else:
            self.selected_character2.change_x = 0

        if keys[pygame.K_SPACE]:
            if self.selected_character2.on_ground:
                jump_velocity = self._character_stat(
                    char_for_specific_ability1, "jump", 10
                )
                self.selected_character2.change_y = -jump_velocity * getattr(
                    self.selected_character2, "jump_boost", 1.0
                )
                self.selected_character2.on_ground = False
            self.selected_character2.jump_pressed = True
        else:
            self.selected_character2.jump_pressed = False


        if keys[pygame.K_w] and not self.selected_character2.shoot_pressed and not projectile1.status:
            self._launch_duel_projectile(projectile1, self.selected_character2)
        self.selected_character2.shoot_pressed = keys[pygame.K_w]

        self._advance_duel_projectile(projectile1)

        if self.selected_character2.rect.left < 0:
            self.selected_character2.rect.left = 0
            self.selected_character2.change_x = 0
        elif self.selected_character2.rect.right > WINDOW_WIDTH:
            self.selected_character2.rect.right = WINDOW_WIDTH
            self.selected_character2.change_x = 0

    def _handle_duel_player2_input(self, char_for_specific_ability2, keys, projectile2):
        """Move, jump and shoot for player 2, then apply fast-fall for both."""
        p2_speed = self._character_stat(char_for_specific_ability2, "duel_speed", 5)
        if keys[pygame.K_LEFT]:
            self.selected_character3.change_x = -p2_speed * getattr(
                self.selected_character3, "speed_boost", 1.0
            )
            self.selected_character3.facing_right_to_left = True
        elif keys[pygame.K_RIGHT]:
            self.selected_character3.change_x = p2_speed * getattr(
                self.selected_character3, "speed_boost", 1.0
            )
            self.selected_character3.facing_right_to_left = False
        else:
            self.selected_character3.change_x = 0

        if keys[pygame.K_UP]:
            if self.selected_character3.on_ground:
                jump_velocity = self._character_stat(
                    char_for_specific_ability2, "jump", 10
                )
                self.selected_character3.change_y = -jump_velocity * getattr(
                    self.selected_character3, "jump_boost", 1.0
                )
                self.selected_character3.on_ground = False
            self.selected_character3.jump_pressed = True
        else:
            self.selected_character3.jump_pressed = False


        if keys[pygame.K_RCTRL] and not self.selected_character3.shoot_pressed and not projectile2.status:
            self._launch_duel_projectile(projectile2, self.selected_character3)
        self.selected_character3.shoot_pressed = keys[pygame.K_RCTRL]

        self._advance_duel_projectile(projectile2)

        if self.selected_character3.rect.left < 0:
            self.selected_character3.rect.left = 0
            self.selected_character3.change_x = 0
        elif self.selected_character3.rect.right > WINDOW_WIDTH:
            self.selected_character3.rect.right = WINDOW_WIDTH
            self.selected_character3.change_x = 0

        if keys[pygame.K_DOWN] and not self.selected_character3.on_ground:
            self.selected_character3.change_y += self.gravity*2

        if keys[pygame.K_s] and not self.selected_character2.on_ground:
            self.selected_character2.change_y += self.gravity*2

    def _update_duel_physics(self):
        """Apply gravity and collisions to both fighters."""
        for char in [self.selected_character2, self.selected_character3]:
            if char.is_frozen:
                char.change_x = 0
                char.change_y = 0
            elif char.change_y < 10:
                char.change_y += self.gravity

            char.rect.y += char.change_y
            char.on_ground = False
            char.check_vertical_collisions(self.map_blocks)

            char.rect.x += char.change_x
            char.check_horizontal_collisions(self.map_blocks)
            char.update_freeze()

            if char.rect.left < 0:
                char.rect.left = 0
                char.change_x = 0
            elif char.rect.right > WINDOW_WIDTH:
                char.rect.right = WINDOW_WIDTH
                char.change_x = 0

    def _resolve_duel_powerups_and_projectiles(self, keys, projectile1, projectile2):
        """Handle power-ups and projectile hits."""
        self._handle_duel_powerups(keys)

        for powerup in self.powerups:
            if powerup.active:
                self.screen.blit(
                    powerup.image,
                    (powerup.rect.x - int(self.camera_x), powerup.rect.y - int(self.camera_y)),
                )

        for projectile, attacker, target in (
            (projectile1, self.selected_character2, self.selected_character3),
            (projectile2, self.selected_character3, self.selected_character2),
        ):
            if projectile.status and projectile.rect.colliderect(target.rect):
                self._damage_duel_player(
                    attacker, target, attacker.damage * attacker.damage_booster
                )
                projectile.status = False

    def _update_duel_animation_and_melee(self, controls1, controls2, projectile1, projectile2):
        """Advance animations and apply melee and wizard-range damage."""
        dt = self.clock.get_time()
        self.selected_character2.update_animation_state(projectile1.status, controls1)
        self.selected_character2.animator.update(dt)
        self.selected_character3.update_animation_state(projectile2.status, controls2)
        self.selected_character3.animator.update(dt)

        self._apply_duel_melee(self.selected_character2, self.selected_character3)
        self._apply_duel_melee(self.selected_character3, self.selected_character2)
        self._apply_duel_wizard_range(self.selected_character2, self.selected_character3)
        self._apply_duel_wizard_range(self.selected_character3, self.selected_character2)

    def _check_duel_winner(self):
        """Detect a defeated fighter and show the game-over screen. Returns True if the duel ended."""
        player1_lost = (
            self.selected_character2.health <= 0
            or self.selected_character2.rect.top >= WINDOW_HEIGHT
            or self.selected_character2.rect.right < 0
            or self.selected_character2.rect.left >= WINDOW_WIDTH
        )
        player2_lost = (
            self.selected_character3.health <= 0
            or self.selected_character3.rect.top >= WINDOW_HEIGHT
            or self.selected_character3.rect.right < 0
            or self.selected_character3.rect.left >= WINDOW_WIDTH
        )
        if player1_lost or player2_lost:
            self.two_player_winner = (
                0 if player1_lost and player2_lost else (2 if player1_lost else 1)
            )
            self._draw_duel_game_over()
            return True
        return False

    def _draw_duel_fighters_and_health(self, projectile1, projectile2):
        """Draw both fighters, their projectiles and health."""
        self.selected_character2.draw(self.screen, 0, 0, 1)
        if projectile1.status:
            projectile1.draw(self.screen)
        if projectile2.status:
            projectile2.draw(self.screen)
        self.selected_character3.draw(self.screen, 0, 0, 2)
        health1 = font_small.render(
            f"P1: {max(0, int(self.selected_character2.health))}",
            True,
            (255, 255, 255),
        )
        health2 = font_small.render(
            f"P2: {max(0, int(self.selected_character3.health))}",
            True,
            (255, 255, 255),
        )
        self.screen.blit(health1, (20, 20))
        self.screen.blit(health2, (WINDOW_WIDTH - health2.get_width() - 20, 20))

    def draw_two_player_char_select(self, player_num):
        self.draw("story_mode")
        self._draw_character_selection()


    def taunt_active(self):
        return (
            self.boss_taunt_text is not None
            and pygame.time.get_ticks() - self.boss_taunt_timer < TAUNT_DISPLAY_MS
        )

    def wrap_text(self, text, font, max_width):
        words = text.split()
        lines = []
        current_line = ""

        for word in words:
            test_line = f"{current_line} {word}".strip()
            if font.size(test_line)[0] <= max_width:
                current_line = test_line
            elif current_line:
                lines.append(current_line)
                current_line = word
            else:
                lines.append(word)
        if current_line:
            lines.append(current_line)

        return lines

    def reset_to_menu(self):
        self.state = "menu"
        self.two_player_winner = None
        self.map_ready = False
        self.selected_character = None
        self.tutorial_character_selected = False
        self.tutorial_map_selection = False
        self.tutorial_phase = 0
        self.two_player_stage = 0
        self.p1_character = None
        self.p2_character = None
        self.char = None
        self.char_for_specific_ability = None
        self.char_for_specific_ability1 = None
        self.char_for_specific_ability2 = None
        self.selected_map = None
        self.selected_character2 = None
        self.selected_character3 = None
        self.current_level = 0
        self.enemy_projectlies = []
        self.boss_spawn_triggered = set()
        self.last_change_time = time.time()
        self.change_blinking = 1
        self.width = WINDOW_WIDTH
        self.counter_for_blinking = 3
        self.may_i_go = False
        self.building_map = True


if __name__ == "__main__":
    from run_game import main

    main()
