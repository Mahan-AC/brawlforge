import pygame

from src.utils import load_image

def load_sprite_sheet(path, frame_width, frame_height):
    sheet = load_image(path).convert_alpha()
    sheet_width, sheet_height = sheet.get_size()
    frames = []

    for y in range(0, sheet_height, frame_height):
        for x in range(0, sheet_width, frame_width):
            frame = sheet.subsurface(pygame.Rect(x, y, frame_width, frame_height))
            frames.append(frame)
    return frames

class Animation:
    def __init__(self, frames, frame_duration):
        self.frames = frames  
        self.frame_duration = frame_duration
        self.timer = 0
        self.index = 0

    def update(self, x):
        self.timer += x
        if self.timer >= self.frame_duration:
            self.timer = 0
            self.index = (self.index + 1) % len(self.frames)

    def get_frame(self):
        return self.frames[self.index]

class Animator:
    def __init__(self):
        self.animations = {}
        self.current = None

    def add(self, name, animation):
        self.animations[name] = animation

    def play(self, name):
        if self.current != self.animations[name]:
            self.current = self.animations[name]
            self.current.index = 0
            self.current.timer = 0

    def update(self, dt):
        if self.current:
            self.current.update(dt)

    def get_frame(self):
        if self.current:
            return self.current.get_frame()