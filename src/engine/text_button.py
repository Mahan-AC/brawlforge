import pygame
from config import BLACK, HOVER_COLOR, TEXT_COLOR, BROWN
from config import font_medium, font_small  

class TextButton:
    def __init__(self, x, y, width, height, text, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.is_hovered = False
        self.normal_color = BLACK
        self.hover_color = HOVER_COLOR
        self.text_color = TEXT_COLOR
        self.border_radius = 50
        if text == "Brawlforge":
            self.text_color = BROWN
            self.normal_color = (0, 0, 0, 0)  # Fully transparent background
            self.border_radius = 100

    def draw(self, surface, scale=False):
        # Draw button background
        color = self.hover_color if self.is_hovered else self.normal_color
        pygame.draw.rect(surface, color, self.rect, border_radius=self.border_radius)
        pygame.draw.rect(surface, BLACK, self.rect, 10, border_radius=self.border_radius)  # Border

        # Draw button text
        text_surf = font_medium.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
        if scale is True:
            text_surf = font_small.render(self.text, True, self.text_color)
            text_rect = text_surf.get_rect(center=self.rect.center)
            surface.blit(text_surf, text_rect)

        # Add glow effect when hovered
        if self.is_hovered:
            glow = pygame.Surface((self.rect.width + 20, self.rect.height + 20), pygame.SRCALPHA)
            pygame.draw.rect(glow, (*HOVER_COLOR, 30), glow.get_rect(), border_radius=self.border_radius)
            surface.blit(glow, (self.rect.x - 10, self.rect.y - 10))

    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        return self.is_hovered

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.is_hovered:
            if self.action:
                return self.action
        return None
