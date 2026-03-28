import sys
import random
import pygame
import math

WIDTH, HEIGHT = 1000, 600
FPS = 60

pygame.init()
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Fun VR (Pseudo-VR)')
CLOCK = pygame.time.Clock()

font = pygame.font.SysFont('freesansbold', 24)
bigfont = pygame.font.SysFont('freesansbold', 40)

# Simulated VR world state
player_pos = [0.0, 0.0]  # x, y in world
player_angle = 0.0  # radians
fov = math.pi / 3

# Targets floating in world
targets = []

for i in range(20):
    targets.append([
        random.uniform(-25, 25),
        random.uniform(-20, 20),
        random.choice(['🚀', '✨', '🎮', '🕹️', '🎯'])
    ])

def fire_bullet():
    global bullets
    bullets.append([
        player_pos[0],
        player_pos[1],
        math.cos(player_angle) * BULLET_SPEED,
        math.sin(player_angle) * BULLET_SPEED,
        BULLET_LIFETIME
    ])

score = 0
BULLET_SPEED = 35.0
BULLET_LIFETIME = 1.2  # seconds
bullets = []  # each bullet: [x, y, dx, dy, life]


def draw_scene():
    # sky and floor
    WIN.fill((22, 55, 120))
    pygame.draw.rect(WIN, (40, 60, 40), (0, HEIGHT * 0.65, WIDTH, HEIGHT * 0.35))

    # HUD
    text = font.render(f'Score: {score}', True, (255, 255, 255))
    WIN.blit(text, (20, 20))
    text2 = font.render('WASD to move, mouse left/right to look, SPACE to jump (boost), Click to shoot', True, (230, 230, 230))
    WIN.blit(text2, (20, 50))

    # draw a simple head-reticule
    pygame.draw.circle(WIN, (255, 50, 50), (WIDTH // 2, HEIGHT // 2), 8, 2)
    pygame.draw.line(WIN, (255, 255, 255), (WIDTH//2, HEIGHT//2+12), (WIDTH//2, HEIGHT//2+35), 2)

    # draw targets in field of view
    for tx, ty, icon in targets:
        # world offset from player
        dx = tx - player_pos[0]
        dy = ty - player_pos[1]
        dist = math.hypot(dx, dy)
        if dist < 0.001:
            continue

        angle_to_target = math.atan2(dy, dx)
        relative_angle = (angle_to_target - player_angle + math.pi * 3) % (2 * math.pi) - math.pi
        if abs(relative_angle) < fov / 2 and dist < 30:
            depth = max(0.25, 1 - dist / 30)
            screen_x = WIDTH / 2 + math.tan(relative_angle) * (WIDTH / 1.2)
            screen_y = HEIGHT * 0.5 + (0.5 - depth) * HEIGHT * 0.7

            size = int(28 + depth * 80)
            icon_surface = font.render(icon, True, (255, 255, 255))
            icon_rect = icon_surface.get_rect(center=(screen_x, screen_y))
            WIN.blit(icon_surface, icon_rect)

            # draw some depth shimmer
            alpha = int(160 * depth)
            glow = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 255, 80, alpha), (size, size), int(size * depth))
            WIN.blit(glow, glow.get_rect(center=(screen_x, screen_y)))

    # Draw bullets in world space
    for bx, by, _, _, _ in bullets:
        sx = WIDTH // 2 + (bx - player_pos[0]) * 18
        sy = HEIGHT // 2 - (by - player_pos[1]) * 18
        if 0 <= sx <= WIDTH and 0 <= sy <= HEIGHT:
            pygame.draw.circle(WIN, (255, 180, 50), (int(sx), int(sy)), 5)


def run_game():
    global player_angle, score, bullets
    velocity = [0.0, 0.0]
    jump_timer = 0
    running = True
    pygame.event.set_grab(True)
    pygame.mouse.set_visible(False)

    while running:
        dt = CLOCK.tick(FPS) / 1000

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_SPACE:
                    jump_timer = 0.3

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # left click
                    fire_bullet()

        mx, my = pygame.mouse.get_rel()
        player_angle += mx * 0.003

        keys = pygame.key.get_pressed()
        move_speed = 10 * dt
        if keys[pygame.K_w]:
            player_pos[0] += math.cos(player_angle) * move_speed
            player_pos[1] += math.sin(player_angle) * move_speed
        if keys[pygame.K_s]:
            player_pos[0] -= math.cos(player_angle) * move_speed
            player_pos[1] -= math.sin(player_angle) * move_speed
        if keys[pygame.K_a]:
            player_pos[0] += math.cos(player_angle - math.pi/2) * move_speed
            player_pos[1] += math.sin(player_angle - math.pi/2) * move_speed
        if keys[pygame.K_d]:
            player_pos[0] += math.cos(player_angle + math.pi/2) * move_speed
            player_pos[1] += math.sin(player_angle + math.pi/2) * move_speed

        if jump_timer > 0:
            jump_timer -= dt
            scale = 1.0 + 0.2 * math.sin(jump_timer * 15)
            pygame.transform.scale(WIN, (int(WIDTH * scale), int(HEIGHT * scale)))

        # Update bullets
        for bullet in bullets[:]:
            bullet[0] += bullet[2] * dt
            bullet[1] += bullet[3] * dt
            bullet[4] -= dt
            if bullet[4] <= 0:
                bullets.remove(bullet)

        # Check bullet-target collisions
        for bullet in bullets[:]:
            for i, (tx, ty, icon) in enumerate(targets):
                if math.hypot(bullet[0] - tx, bullet[1] - ty) < 1.5:
                    score += 10
                    targets.pop(i)
                    targets.append([random.uniform(-25, 25), random.uniform(-20, 20), random.choice(['🚀', '✨', '🎮', '🕹️', '🎯'])])
                    bullets.remove(bullet)
                    break

        draw_scene()

        if not targets:
            draw_text = bigfont.render('You found them all! Great job!', True, (255, 230, 80))
            WIN.blit(draw_text, (WIDTH // 2 - draw_text.get_width()//2, HEIGHT - 60))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    run_game()
