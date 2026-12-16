import math
import os
import struct
import wave
import pygame


class AssetManager:

  def __init__(self):
    self.images = {}
    self.sounds = {}

  def load_all(self):
    self.images["bg"] = self._load_image("bg.png", (1280, 520))
    self.images["player"] = self._load_image("player.png", (40, 50))
    self.images["platform"] = self._load_image("platform.png", (40, 40))
    self.images["spike"] = self._load_image("spike.png", (40, 40))
    self.images["coin"] = self._load_image("coin.png", (24, 24))
    self.images["finish"] = self._load_image("finish.png", (40, 60))

    self.sounds["jump"] = self._load_sound("jump.wav")
    self.sounds["coin"] = self._load_sound("coin.wav")
    self.sounds["die"] = self._load_sound("die.wav")
    self.sounds["win"] = self._load_sound("win.wav")

  def _load_image(self, filename, size):
    os.makedirs("assets", exist_ok=True)
    path = os.path.join("assets", filename)


    if not os.path.exists(path):
      surf = self._generate_fallback(filename, size)
      pygame.image.save(surf, path)

    img = pygame.image.load(path).convert_alpha()
    return pygame.transform.smoothscale(img, size)

  def _generate_fallback(self, filename, size):
    w, h = size
    surf = pygame.Surface((w, h), pygame.SRCALPHA)

    if filename == "bg.png":
      surf.fill((135, 206, 235))
      pygame.draw.rect(surf, (100, 180, 100), (0, h - 80, w, 80))
      for cx in (200, 550, 950):
        pygame.draw.ellipse(surf, (255, 255, 255), (cx, 70, 140, 45))
    elif filename == "player.png":
      pygame.draw.rect(surf, (60, 190, 90), (4, 6, w - 8, h - 6), border_radius=8)
      pygame.draw.circle(surf, (255, 255, 255), (14, 18), 5)
      pygame.draw.circle(surf, (255, 255, 255), (26, 18), 5)
      pygame.draw.circle(surf, (20, 20, 20), (15, 18), 2)
      pygame.draw.circle(surf, (20, 20, 20), (27, 18), 2)
    elif filename == "platform.png":
      surf.fill((139, 90, 43))
      pygame.draw.rect(surf, (76, 175, 80), (0, 0, w, 10))
      pygame.draw.rect(surf, (90, 55, 25), (0, 0, w, h), 2)
    elif filename == "spike.png":
      pygame.draw.polygon(
          surf, (180, 185, 195), [(0, h), (w // 4, 6), (w // 2, h)]
      )
      pygame.draw.polygon(
          surf, (180, 185, 195), [(w // 2, h), (w * 3 // 4, 6), (w, h)]
      )
    elif filename == "coin.png":
      pygame.draw.circle(surf, (255, 200, 20), (w // 2, h // 2), w // 2 - 1)
      pygame.draw.circle(surf, (255, 240, 120), (w // 2 - 3, h // 2 - 3), 3)
    elif filename == "finish.png":
      pygame.draw.rect(surf, (220, 220, 220), (4, 4, 4, h - 4))
      pygame.draw.polygon(surf, (230, 50, 50), [(8, 6), (w - 4, 16), (8, 28)])

    return surf

  def _load_sound(self, filename):
    os.makedirs("assets", exist_ok=True)
    path = os.path.join("assets", filename)
    if not os.path.exists(path):
      self._generate_audio(filename, path)
    if os.path.exists(path):
      return pygame.mixer.Sound(path)
    return None

  def play_sound(self, name):
    if self.sounds.get(name):
      self.sounds[name].play()

  def play_music(self, filename="music.mp3", volume=0.1):
    os.makedirs("assets", exist_ok=True)
    path = os.path.join("assets", filename)

    if os.path.exists(path):
      try:
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(-1)
      except pygame.error as e:
        print(f"Ошибка загрузки музыки ({filename}): {e}")
    else:
      print(f"Файл {path} не найден. Закинь трек в папку assets.")

  def _generate_audio(self, filename, path):
    sample_rate = 22050
    samples = []

    if filename == "jump.wav":
      duration = 0.15
      for i in range(int(sample_rate * duration)):
        t = i / sample_rate
        freq = 300 + (t / duration) * 400
        val = int(16000 * (1 - t / duration) * math.sin(2 * math.pi * freq * t))
        samples.append(val)
    elif filename == "coin.wav":
      for freq, dur in [(987.77, 0.08), (1318.51, 0.18)]:
        for i in range(int(sample_rate * dur)):
          t = i / sample_rate
          val = int(16000 * (1 - t / dur) * math.sin(2 * math.pi * freq * t))
          samples.append(val)
    elif filename == "die.wav":
      duration = 0.35
      for i in range(int(sample_rate * duration)):
        t = i / sample_rate
        freq = 250 - (t / duration) * 180
        wave_sign = 1 if math.sin(2 * math.pi * freq * t) >= 0 else -1
        val = int(12000 * (1 - t / duration) * wave_sign)
        samples.append(val)
    elif filename == "win.wav":
      for freq in [523.25, 659.25, 783.99, 1046.50]:
        dur = 0.12
        for i in range(int(sample_rate * dur)):
          t = i / sample_rate
          val = int(16000 * (1 - t / dur) * math.sin(2 * math.pi * freq * t))
          samples.append(val)

    if samples:
      with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack("<" + "h" * len(samples), *samples))
