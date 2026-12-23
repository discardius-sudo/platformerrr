import math
import random
import pygame
from assets import AssetManager
from level import LEVELS, TILE_SIZE
from player import Player

WIDTH, HEIGHT = 960, 540
FPS = 60


class Particle:
    def __init__(self, pos, color):
        self.pos = pygame.Vector2(pos)
        angle = random.uniform(-math.pi, 0)
        speed = random.uniform(50, 210)
        self.vel = pygame.Vector2(math.cos(angle) * speed, math.sin(angle) * speed)
        self.color = color
        self.life = random.uniform(0.25, 0.55)
        self.max_life = self.life
        self.radius = random.uniform(2.5, 5.0)

    def update(self, dt):
        self.life -= dt
        self.vel.y += 420 * dt
        self.pos += self.vel * dt

    def draw(self, surface, cam):
        if self.life <= 0:
            return
        ratio = self.life / self.max_life
        r = max(1, int(self.radius * ratio))
        pygame.draw.circle(
            surface,
            self.color,
            (int(self.pos.x - cam.x), int(self.pos.y - cam.y)),
            r,
        )


class Game:
    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("SkyHop — 2D Platformer")
        self.clock = pygame.time.Clock()

        self.font_lg = pygame.font.SysFont("segoeui", 46, bold=True)
        self.font_md = pygame.font.SysFont("segoeui", 24, bold=True)
        self.font_sm = pygame.font.SysFont("segoeui", 18)

        self.assets = AssetManager()
        self.assets.play_music()

        self.state = "menu"
        self.level_idx = 0
        self.particles = []
        self.camera = pygame.Vector2(0, 0)
        self.shake_timer = 0.0
        self.elapsed = 0.0
        self.total_coins = 0

        self.bg_surface = self._build_sky_gradient()
        self.load_level(0)

    def _build_sky_gradient(self):
        surf = pygame.Surface((WIDTH, HEIGHT))
        r1, g1, b1 = 22, 30, 56
        r2, g2, b2 = 68, 108, 158
        for y in range(HEIGHT):
            t = y / HEIGHT
            c = (
                int(r1 + (r2 - r1) * t),
                int(g1 + (g2 - g1) * t),
                int(b1 + (b2 - b1) * t),
            )
            pygame.draw.line(surf, c, (0, y), (WIDTH, y))
        return surf

    def load_level(self, idx):
        self.level_idx = idx
        grid = LEVELS[idx]
        self.platforms = []
        self.platform_types = []
        self.spikes = []
        self.coins = []
        self.finish_rect = None
        sx, sy = 60, 60

        for r, row in enumerate(grid):
            for c, ch in enumerate(row):
                x, y = c * TILE_SIZE, r * TILE_SIZE
                if ch == "#":
                    rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
                    self.platforms.append(rect)
                    has_top = r > 0 and grid[r - 1][c] == "#"
                    self.platform_types.append("tile_dirt" if has_top else "tile_top")
                elif ch == "^":
                    self.spikes.append(pygame.Rect(x + 8, y + 14, TILE_SIZE - 16, TILE_SIZE - 14))
                elif ch == "C":
                    self.coins.append(pygame.Rect(x + 8, y + 8, 24, 24))
                elif ch == "F":
                    self.finish_rect = pygame.Rect(x, y - 20, 40, 60)
                elif ch == "P":
                    sx, sy = x + 5, y - 2

        self.level_width = len(grid[0]) * TILE_SIZE
        self.level_height = len(grid) * TILE_SIZE
        self.player = Player(sx, sy)
        self.particles.clear()
        self.camera.update(
            max(0, sx - WIDTH // 3),
            max(0, sy - HEIGHT // 2),
        )

    def emit_particles(self, pos, color, count=10):
        for _ in range(count):
            self.particles.append(Particle(pos, color))

    def trigger_shake(self, duration=0.22):
        self.shake_timer = max(self.shake_timer, duration)

    def draw_parallax(self):
        self.screen.blit(self.bg_surface, (0, 0))

        for speed, color, base_h, step in [
            (0.15, (36, 52, 86), 190, 220),
            (0.32, (46, 68, 108), 130, 160),
        ]:
            offset = int(self.camera.x * speed) % step
            for x in range(-step, WIDTH + step * 2, step):
                px = x - offset
                peak_h = base_h + ((x + offset) // step % 3) * 28
                pts = [
                    (px - step // 2, HEIGHT),
                    (px + step // 2, HEIGHT - peak_h),
                    (px + step + step // 2, HEIGHT),
                ]
                pygame.draw.polygon(self.screen, color, pts)

    def update(self, dt):
        if self.state != "playing":
            return

        self.elapsed += dt
        self.player.update(dt, self.platforms, self.assets.sounds, self.emit_particles)

        for coin in self.coins[:]:
            if self.player.rect.colliderect(coin):
                self.coins.remove(coin)
                self.total_coins += 1
                self.assets.sounds["coin"].play()
                self.emit_particles(coin.center, (255, 220, 75), 14)

        died = self.player.rect.top > self.level_height + 80
        if not died:
            for spike in self.spikes:
                if self.player.rect.colliderect(spike):
                    died = True
                    break

        if died:
            self.assets.sounds["die"].play()
            self.emit_particles(self.player.rect.center, (245, 90, 90), 26)
            self.trigger_shake(0.28)
            self.player.reset()

        if self.finish_rect and self.player.rect.colliderect(self.finish_rect):
            self.assets.sounds["win"].play()
            self.emit_particles(self.finish_rect.center, (100, 240, 150), 30)
            if self.level_idx + 1 < len(LEVELS):
                self.load_level(self.level_idx + 1)
            else:
                self.state = "win"

        for p in self.particles[:]:
            p.update(dt)
            if p.life <= 0:
                self.particles.remove(p)

        look_ahead = 70 if self.player.facing_right else -70
        target_x = self.player.rect.centerx + look_ahead - WIDTH // 2
        target_y = self.player.rect.centery - HEIGHT // 2 - 20

        target_x = max(0, min(max(0, self.level_width - WIDTH), target_x))
        target_y = max(0, min(max(0, self.level_height - HEIGHT), target_y))

        self.camera.x += (target_x - self.camera.x) * min(1.0, 6.5 * dt)
        self.camera.y += (target_y - self.camera.y) * min(1.0, 6.5 * dt)

        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)

    def draw_world(self):
        self.draw_parallax()

        cam = pygame.Vector2(self.camera)
        if self.shake_timer > 0:
            cam.x += random.randint(-6, 6)
            cam.y += random.randint(-6, 6)

        for rect, tile_type in zip(self.platforms, self.platform_types):
            if rect.right < cam.x - 40 or rect.left > cam.x + WIDTH + 40:
                continue
            self.screen.blit(
                self.assets.images[tile_type],
                (rect.x - int(cam.x), rect.y - int(cam.y)),
            )

        for spike in self.spikes:
            self.screen.blit(
                self.assets.images["spike"],
                (spike.x - 8 - int(cam.x), spike.y - 14 - int(cam.y)),
            )

        bob = math.sin(pygame.time.get_ticks() * 0.006) * 4
        for coin in self.coins:
            self.screen.blit(
                self.assets.images["coin"],
                (coin.x - int(cam.x), coin.y + int(bob) - int(cam.y)),
            )

        if self.finish_rect:
            self.screen.blit(
                self.assets.images["finish"],
                (self.finish_rect.x - int(cam.x), self.finish_rect.y - int(cam.y)),
            )

        for p in self.particles:
            p.draw(self.screen, cam)

        self.player.draw(self.screen, self.assets.images["player"], cam)

    def draw_hud(self):
        panel = pygame.Surface((260, 44), pygame.SRCALPHA)
        pygame.draw.rect(panel, (15, 20, 35, 175), (0, 0, 260, 44), border_radius=12)
        self.screen.blit(panel, (16, 16))

        info = f"Ур. {self.level_idx + 1}/{len(LEVELS)}   Монеты: {self.total_coins}   {self.elapsed:.1f}с"
        txt = self.font_sm.render(info, True, (240, 245, 255))
        self.screen.blit(txt, (30, 27))

    def draw_overlay(self, title, subtitle, hint):
        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((12, 16, 28, 185))
        self.screen.blit(dim, (0, 0))

        t1 = self.font_lg.render(title, True, (255, 255, 255))
        t2 = self.font_md.render(subtitle, True, (150, 205, 255))
        t3 = self.font_sm.render(hint, True, (200, 210, 225))

        self.screen.blit(t1, t1.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 55)))
        self.screen.blit(t2, t2.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 5)))
        self.screen.blit(t3, t3.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 65)))

    def run(self):
        running = True
        while running:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if self.state == "menu" and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                        self.state = "playing"
                    elif self.state == "win" and event.key == pygame.K_r:
                        self.total_coins = 0
                        self.elapsed = 0.0
                        self.load_level(0)
                        self.state = "playing"
                    elif self.state == "playing":
                      if event.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                        self.player.queue_jump()
                      elif event.key == pygame.K_r:
                        self.load_level(self.level_idx)

                    while running:
                      dt = min(0.05, self.clock.tick(FPS) / 1000.0)

                      for event in pygame.event.get():
                        if event.type == pygame.QUIT:
                          running = False
                        elif event.type == pygame.KEYDOWN:
                          if self.state == "menu" and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                            self.state = "playing"
                          elif self.state == "win" and event.key == pygame.K_r:
                            self.total_coins = 0
                            self.elapsed = 0.0
                            self.load_level(0)
                            self.state = "playing"
                          elif self.state == "playing":
                            if event.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                              self.player.queue_jump()
                            elif event.key == pygame.K_r:
                              self.load_level(self.level_idx)

                      self.update(dt)
                      self.draw_world()

                      if self.state == "playing":
                        self.draw_hud()
                      elif self.state == "menu":
                        self.draw_overlay(
                          "SKYHOP",
                          "A / D — бег   |   SPACE — прыжок и двойной прыжок",
                          "Нажми SPACE, чтобы начать",
                        )
                      elif self.state == "win":
                        self.draw_overlay(
                          "УРОВНИ ПРОЙДЕНЫ!",
                          f"Собрано монет: {self.total_coins}   |   Время: {self.elapsed:.1f} сек",
                          "Нажми R, чтобы сыграть заново",
                        )

                      pygame.display.flip()

        pygame.quit()

if __name__ == "__main__":
  Game().run()




