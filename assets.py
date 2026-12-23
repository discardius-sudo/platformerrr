import os
import math
import array
import random
import pygame


class AssetManager:
    def __init__(self, folder="assets"):
        self.folder = folder
        self.images = {}
        self.sounds = {}
        self._load_all()

    def _load_all(self):
        self.images["player"] = self._get_image("player.png", (32, 44), self._make_player)
        self.images["tile_top"] = self._get_image("tile_top.png", (40, 40), self._make_tile_top)
        self.images["tile_dirt"] = self._get_image("tile_dirt.png", (40, 40), self._make_tile_dirt)
        self.images["spike"] = self._get_image("spike.png", (40, 40), self._make_spike)
        self.images["coin"] = self._get_image("coin.png", (24, 24), self._make_coin)
        self.images["finish"] = self._get_image("finish.png", (40, 60), self._make_finish)

        self.sounds["jump"] = self._get_sound("jump.wav", 320, 640, 0.14)
        self.sounds["double_jump"] = self._get_sound("double_jump.wav", 480, 880, 0.14)
        self.sounds["coin"] = self._get_sound("coin.wav", 700, 1150, 0.12)
        self.sounds["die"] = self._get_sound("die.wav", 300, 90, 0.30)
        self.sounds["win"] = self._get_sound("win.wav", 440, 880, 0.35)

    def _get_image(self, filename, size, fallback_fn):
        path = os.path.join(self.folder, filename)
        if os.path.exists(path):
            img = pygame.image.load(path).convert_alpha()
            return pygame.transform.smoothscale(img, size)
        return fallback_fn(size)

    def _get_sound(self, filename, start_freq, end_freq, duration):
        path = os.path.join(self.folder, filename)
        if os.path.exists(path):
            return pygame.mixer.Sound(path)
        return self._synth_sound(start_freq, end_freq, duration)

    def play_music(self):
        path = os.path.join(self.folder, "music.mp3")
        if os.path.exists(path):
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(0.35)
            pygame.mixer.music.play(-1)

    def _make_player(self, size):
        surf = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(surf, (66, 135, 245), (2, 10, 28, 34), border_radius=8)
        pygame.draw.rect(surf, (110, 170, 255), (5, 12, 22, 12), border_radius=5)
        pygame.draw.rect(surf, (255, 255, 255), (16, 16, 10, 8), border_radius=3)
        pygame.draw.circle(surf, (20, 25, 40), (22, 20), 2)
        pygame.draw.rect(surf, (245, 80, 80), (0, 6, 32, 6), border_radius=3)
        return surf

    def _make_tile_top(self, size):
        w, h = size
        surf = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(surf, (82, 58, 42), (0, 0, w, h), border_radius=4)
        pygame.draw.rect(surf, (62, 42, 30), (4, 14, w - 8, h - 18), border_radius=3)
        pygame.draw.rect(surf, (76, 187, 92), (0, 0, w, 12), border_radius=4)
        pygame.draw.rect(surf, (108, 217, 118), (2, 2, w - 4, 5), border_radius=2)
        return surf

    def _make_tile_dirt(self, size):
        w, h = size
        surf = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(surf, (74, 52, 38), (0, 0, w, h))
        pygame.draw.circle(surf, (58, 40, 28), (12, 14), 4)
        pygame.draw.circle(surf, (58, 40, 28), (28, 26), 5)
        return surf

    def _make_spike(self, size):
        w, h = size
        surf = pygame.Surface(size, pygame.SRCALPHA)
        points = [(4, h), (w // 2, 8), (w - 4, h)]
        pygame.draw.polygon(surf, (220, 60, 75), points)
        pygame.draw.polygon(surf, (255, 130, 140), [(10, h), (w // 2, 14), (w // 2, h)])
        return surf

    def _make_coin(self, size):
        w, h = size
        surf = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.circle(surf, (245, 190, 40), (w // 2, h // 2), w // 2 - 1)
        pygame.draw.circle(surf, (255, 230, 100), (w // 2, h // 2), w // 2 - 4)
        pygame.draw.rect(surf, (215, 155, 20), (w // 2 - 2, 6, 4, h - 12), border_radius=2)
        return surf

    def _make_finish(self, size):
        w, h = size
        surf = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(surf, (210, 215, 225), (6, 4, 4, h - 4), border_radius=2)
        pygame.draw.polygon(surf, (95, 230, 145), [(10, 6), (w - 2, 16), (10, 28)])
        return surf

    def _synth_sound(self, f_start, f_end, duration):
        sample_rate = 22050
        n_samples = int(sample_rate * duration)
        buf = array.array("h")
        for i in range(n_samples):
            t = i / n_samples
            freq = f_start + (f_end - f_start) * t
            env = (1.0 - t) ** 1.5
            val = math.sin(2 * math.pi * freq * (i / sample_rate))
            sample = int(val * env * 12000)
            buf.append(sample)
        return pygame.mixer.Sound(buffer=buf)
