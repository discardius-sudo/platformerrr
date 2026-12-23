import pygame

class Player:
    def __init__(self, x, y):
        self.spawn_pos = (x, y)
        self.rect = pygame.Rect(x, y, 30, 42)
        self.vel = pygame.Vector2(0, 0)

        self.speed = 350.0
        self.gravity = 1350.0
        self.jump_force = -600.0
        self.double_jump_force = -530.0

        self.on_ground = False
        self.jumps_left = 2
        self.facing_right = True

        self.coyote_timer = 0.0
        self.jump_buffer = 0.0
        self.scale = pygame.Vector2(1.0, 1.0)

    def reset(self):
        self.rect.topleft = self.spawn_pos
        self.vel.update(0, 0)
        self.on_ground = False
        self.jumps_left = 2
        self.coyote_timer = 0.0
        self.jump_buffer = 0.0
        self.scale.update(1.0, 1.0)

    def queue_jump(self):
        self.jump_buffer = 0.16

    def update(self, dt, platforms, sounds, emit_particles):
        keys = pygame.key.get_pressed()
        move_dir = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move_dir -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move_dir += 1

        if move_dir != 0:
            self.facing_right = move_dir > 0

        target_vx = move_dir * self.speed
        accel = 26.0 if self.on_ground else 18.0
        self.vel.x += (target_vx - self.vel.x) * min(1.0, accel * dt)

        if self.on_ground:
            self.coyote_timer = 0.14
            self.jumps_left = 2
        else:
            self.coyote_timer = max(0.0, self.coyote_timer - dt)

        if self.jump_buffer > 0:
            self.jump_buffer = max(0.0, self.jump_buffer - dt)
            if self.coyote_timer > 0:
                self.vel.y = self.jump_force
                self.on_ground = False
                self.coyote_timer = 0.0
                self.jump_buffer = 0.0
                self.jumps_left = 1
                self.scale.update(0.75, 1.3)
                sounds["jump"].play()
                emit_particles(self.rect.midbottom, (230, 235, 245), 8)
            elif self.jumps_left > 0:
                self.vel.y = self.double_jump_force
                self.jumps_left = 0
                self.jump_buffer = 0.0
                self.scale.update(0.78, 1.25)
                sounds["double_jump"].play()
                emit_particles(self.rect.midbottom, (120, 200, 255), 12)

        self.vel.y = min(900.0, self.vel.y + self.gravity * dt)

        self.rect.x += int(round(self.vel.x * dt))
        for tile in platforms:
            if self.rect.colliderect(tile):
                if self.vel.x > 0:
                    self.rect.right = tile.left
                elif self.vel.x < 0:
                    self.rect.left = tile.right
                self.vel.x = 0

        was_on_ground = self.on_ground
        fall_speed = self.vel.y
        self.on_ground = False

        self.rect.y += int(round(self.vel.y * dt))
        for tile in platforms:
            if self.rect.colliderect(tile):
                if self.vel.y > 0:
                    self.rect.bottom = tile.top
                    self.on_ground = True
                    if not was_on_ground and fall_speed > 260:
                        self.scale.update(1.28, 0.74)
                        emit_particles(self.rect.midbottom, (210, 215, 225), 7)
                elif self.vel.y < 0:
                    self.rect.top = tile.bottom
                self.vel.y = 0

        self.scale.x += (1.0 - self.scale.x) * min(1.0, 14.0 * dt)
        self.scale.y += (1.0 - self.scale.y) * min(1.0, 14.0 * dt)

    def draw(self, surface, sprite, camera_offset):
        w = max(8, int(sprite.get_width() * self.scale.x))
        h = max(8, int(sprite.get_height() * self.scale.y))
        scaled = pygame.transform.smoothscale(sprite, (w, h))
        if not self.facing_right:
            scaled = pygame.transform.flip(scaled, True, False)

        draw_x = self.rect.centerx - w // 2 - int(camera_offset.x)
        draw_y = self.rect.bottom - h - int(camera_offset.y)
        surface.blit(scaled, (draw_x, draw_y))
