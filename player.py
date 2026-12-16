import pygame


class Player:

  def __init__(self, x, y):
    self.rect = pygame.Rect(x, y, 40, 50)
    self.vx = 0
    self.vy = 0
    self.speed = 6
    self.jump_power = -14
    self.gravity = 0.7
    self.on_ground = False
    self.facing_right = True

  def handle_input(self, assets):
    keys = pygame.key.get_pressed()
    self.vx = 0
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
      self.vx = -self.speed
      self.facing_right = False
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
      self.vx = self.speed
      self.facing_right = True

    if (
        keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]
    ) and self.on_ground:
      self.vy = self.jump_power
      self.on_ground = False
      assets.play_sound("jump")

  def update(self, platforms):
    # Движение по X
    self.rect.x += self.vx
    for plat in platforms:
      if self.rect.colliderect(plat):
        if self.vx > 0:
          self.rect.right = plat.left
        elif self.vx < 0:
          self.rect.left = plat.right


    self.vy = min(self.vy + self.gravity, 18)
    self.rect.y += int(self.vy)

    self.on_ground = False
    for plat in platforms:
      if self.rect.colliderect(plat):
        if self.vy > 0:
          self.rect.bottom = plat.top
          self.vy = 0
          self.on_ground = True
        elif self.vy < 0:
          self.rect.top = plat.bottom
          self.vy = 0

  def draw(self, screen, image):
    if image:
      
      sprite = (
          image
          if self.facing_right
          else pygame.transform.flip(image, True, False)
      )
      screen.blit(sprite, self.rect)
    else:
      pygame.draw.rect(screen, (70, 160, 255), self.rect, border_radius=6)
