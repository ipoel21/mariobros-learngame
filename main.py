import sys
import pygame


# Window and world setup
WIDTH, HEIGHT = 960, 540
FPS = 60
GRAVITY = 0.8
PLAYER_SPEED = 5
JUMP_SPEED = -15
TILE = 48


SKY = (125, 195, 255)
GROUND = (130, 90, 55)
BLOCK = (180, 120, 65)
PLAYER_COLOR = (220, 20, 60)
ENEMY_COLOR = (25, 25, 25)
COIN_COLOR = (255, 215, 0)
FLAG_COLOR = (60, 180, 75)
TEXT = (255, 255, 255)


LEVEL_WIDTH = 5200


def make_level():
    ground = [
        pygame.Rect(0, HEIGHT - 64, LEVEL_WIDTH, 64),
        pygame.Rect(350, HEIGHT - 170, 220, 20),
        pygame.Rect(700, HEIGHT - 250, 190, 20),
        pygame.Rect(1000, HEIGHT - 320, 180, 20),
        pygame.Rect(1300, HEIGHT - 220, 250, 20),
        pygame.Rect(1700, HEIGHT - 290, 170, 20),
        pygame.Rect(2000, HEIGHT - 360, 200, 20),
        pygame.Rect(2450, HEIGHT - 240, 220, 20),
        pygame.Rect(2800, HEIGHT - 180, 180, 20),
        pygame.Rect(3150, HEIGHT - 310, 220, 20),
        pygame.Rect(3650, HEIGHT - 260, 220, 20),
        pygame.Rect(4100, HEIGHT - 330, 160, 20),
        pygame.Rect(4450, HEIGHT - 230, 200, 20),
    ]

    coin_positions = [
        (400, HEIGHT - 220),
        (760, HEIGHT - 300),
        (1040, HEIGHT - 370),
        (1450, HEIGHT - 270),
        (1760, HEIGHT - 340),
        (2050, HEIGHT - 410),
        (2520, HEIGHT - 290),
        (3200, HEIGHT - 360),
        (3700, HEIGHT - 310),
        (4470, HEIGHT - 280),
    ]
    coins = [pygame.Rect(x, y, 20, 20) for x, y in coin_positions]

    enemies = [
        Enemy(620, HEIGHT - 96, 550, 860),
        Enemy(1550, HEIGHT - 96, 1450, 1870),
        Enemy(2340, HEIGHT - 96, 2260, 2750),
        Enemy(3420, HEIGHT - 96, 3300, 3780),
        Enemy(4300, HEIGHT - 96, 4200, 4630),
    ]

    flag = pygame.Rect(4900, HEIGHT - 250, 20, 186)
    return ground, coins, enemies, flag


class Player:
    def __init__(self):
        self.rect = pygame.Rect(80, HEIGHT - 120, 34, 56)
        self.vx = 0
        self.vy = 0
        self.on_ground = False
        self.alive = True

    def update(self, keys, platforms):
        self.vx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vx = -PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx = PLAYER_SPEED

        if (keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]) and self.on_ground:
            self.vy = JUMP_SPEED
            self.on_ground = False

        self.rect.x += self.vx
        for platform in platforms:
            if self.rect.colliderect(platform):
                if self.vx > 0:
                    self.rect.right = platform.left
                elif self.vx < 0:
                    self.rect.left = platform.right

        self.vy += GRAVITY
        if self.vy > 20:
            self.vy = 20
        self.rect.y += int(self.vy)

        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform):
                if self.vy > 0:
                    self.rect.bottom = platform.top
                    self.vy = 0
                    self.on_ground = True
                elif self.vy < 0:
                    self.rect.top = platform.bottom
                    self.vy = 0

    def draw(self, surface, camera_x):
        draw_rect = self.rect.move(-camera_x, 0)
        pygame.draw.rect(surface, PLAYER_COLOR, draw_rect, border_radius=6)


class Enemy:
    def __init__(self, x, y, left_bound, right_bound):
        self.rect = pygame.Rect(x, y, 38, 32)
        self.vx = 2
        self.left_bound = left_bound
        self.right_bound = right_bound
        self.alive = True

    def update(self):
        if not self.alive:
            return
        self.rect.x += self.vx
        if self.rect.left <= self.left_bound or self.rect.right >= self.right_bound:
            self.vx *= -1

    def draw(self, surface, camera_x):
        if not self.alive:
            return
        draw_rect = self.rect.move(-camera_x, 0)
        pygame.draw.rect(surface, ENEMY_COLOR, draw_rect, border_radius=5)


def draw_text(surface, text, size, x, y):
    font = pygame.font.SysFont("consolas", size, bold=True)
    img = font.render(text, True, TEXT)
    surface.blit(img, (x, y))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("PyMario Bros")
    clock = pygame.time.Clock()

    player = Player()
    platforms, coins, enemies, flag = make_level()

    score = 0
    game_over = False
    win = False

    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r and (game_over or win):
                player = Player()
                platforms, coins, enemies, flag = make_level()
                score = 0
                game_over = False
                win = False

        keys = pygame.key.get_pressed()

        if not game_over and not win:
            player.update(keys, platforms)

            for enemy in enemies:
                enemy.update()

            for enemy in enemies:
                if enemy.alive and player.rect.colliderect(enemy.rect):
                    stomp = player.vy > 0 and player.rect.bottom - enemy.rect.top < 24
                    if stomp:
                        enemy.alive = False
                        player.vy = -11
                        score += 120
                    else:
                        game_over = True

            for coin in coins[:]:
                if player.rect.colliderect(coin):
                    coins.remove(coin)
                    score += 25

            if player.rect.colliderect(flag):
                win = True

            if player.rect.top > HEIGHT + 120:
                game_over = True

        camera_x = player.rect.centerx - WIDTH // 2
        camera_x = max(0, min(camera_x, LEVEL_WIDTH - WIDTH))

        screen.fill(SKY)

        for p in platforms:
            color = GROUND if p.height >= 60 else BLOCK
            pygame.draw.rect(screen, color, p.move(-camera_x, 0))

        for coin in coins:
            c = coin.move(-camera_x, 0)
            pygame.draw.ellipse(screen, COIN_COLOR, c)

        for enemy in enemies:
            enemy.draw(screen, camera_x)

        pole = pygame.Rect(flag.x + 7 - camera_x, flag.y, 6, flag.height)
        pygame.draw.rect(screen, (240, 240, 240), pole)
        pygame.draw.rect(screen, FLAG_COLOR, pygame.Rect(flag.x + 13 - camera_x, flag.y + 8, 28, 18))

        player.draw(screen, camera_x)

        draw_text(screen, f"SCORE: {score}", 26, 20, 16)
        draw_text(screen, "MOVE: A/D or ←/→  JUMP: W/↑/SPACE", 18, 20, 46)

        if game_over:
            draw_text(screen, "GAME OVER", 58, WIDTH // 2 - 160, HEIGHT // 2 - 55)
            draw_text(screen, "Tekan R untuk restart", 28, WIDTH // 2 - 165, HEIGHT // 2 + 8)
        elif win:
            draw_text(screen, "YOU WIN!", 58, WIDTH // 2 - 140, HEIGHT // 2 - 55)
            draw_text(screen, "Tekan R untuk main lagi", 28, WIDTH // 2 - 175, HEIGHT // 2 + 8)

        pygame.display.flip()


if __name__ == "__main__":
    main()

