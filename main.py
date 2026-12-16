import pygame
from assets import AssetManager
from level import LEVELS, Level
from player import Player

WIDTH, HEIGHT = 1280, 520
FPS = 60


def main():
  pygame.init()
  pygame.mixer.init()
  screen = pygame.display.set_mode((WIDTH, HEIGHT))
  pygame.display.set_caption("Platformer")
  clock = pygame.time.Clock()
  font = pygame.font.SysFont("Arial", 28, bold=True)

  assets = AssetManager()
  assets.load_all()
  assets.play_music()

  def load_level(index):
    lvl = Level(LEVELS[index])
    plr = Player(*lvl.spawn_pos)
    return lvl, plr

  current_lvl_idx = 0
  level, player = load_level(current_lvl_idx)
  score = 0
  deaths = 0
  game_completed = False

  running = True
  while running:
    clock.tick(FPS)

    for event in pygame.event.get():
      if event.type == pygame.QUIT:
        running = False
      if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
        current_lvl_idx = 0
        level, player = load_level(current_lvl_idx)
        score = 0
        deaths = 0
        game_completed = False

    if not game_completed:
      player.handle_input(assets)
      player.update(level.platforms)


      for coin in level.coins[:]:
        if player.rect.colliderect(coin):
          level.coins.remove(coin)
          score += 1
          assets.play_sound("coin")


      hit_spike = any(player.rect.colliderect(s) for s in level.spikes)
      if hit_spike or player.rect.top > HEIGHT:
        assets.play_sound("die")
        deaths += 1
        level, player = load_level(current_lvl_idx)


      if level.finish and player.rect.colliderect(level.finish):
        assets.play_sound("win")
        current_lvl_idx += 1
        if current_lvl_idx < len(LEVELS):
          level, player = load_level(current_lvl_idx)
        else:
          game_completed = True

    # --- Отрисовка ---
    if assets.images["bg"]:
      screen.blit(assets.images["bg"], (0, 0))
    else:
      screen.fill((25, 28, 36))

    if not game_completed:
      level.draw(screen, assets)
      player.draw(screen, assets.images["player"])
    else:
      win_text = font.render(
          f"ВСЕ УРОВНИ ПРОЙДЕНЫ! Монет: {score} | Смертей: {deaths} | Рестарт:"
          " [R]",
          True,
          (80, 240, 120),
      )
      screen.blit(win_text, (WIDTH // 2 - win_text.get_width() // 2, HEIGHT // 2))

    # --- HUD ---
    hud = font.render(
        f"Уровень: {min(current_lvl_idx + 1, len(LEVELS))}/{len(LEVELS)} |"
        f" Монеты: {score} | Смерти: {deaths} | Рестарт: [R]",
        True,
        (240, 240, 240),
    )
    screen.blit(hud, (20, 15))

    pygame.display.flip()

  pygame.quit()


if __name__ == "__main__":
  main()
