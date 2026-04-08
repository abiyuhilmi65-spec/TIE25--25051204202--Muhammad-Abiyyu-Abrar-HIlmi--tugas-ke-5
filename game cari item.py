import pygame
import random

pygame.init()

WIDTH = 600
HEIGHT = 400

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Temukan Item Labirin")

BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
WHITE = (255, 255, 255)

font = pygame.font.SysFont(None, 30)
big_font = pygame.font.SysFont(None, 60)

player1_img = pygame.transform.scale(
    pygame.image.load("asset/player_utama.png").convert_alpha(), (30, 30)
)

kunci_img = pygame.transform.scale(
    pygame.image.load("asset/kunci.png").convert_alpha(), (25, 25)
)

tembok_img = pygame.transform.scale(
    pygame.image.load("asset/tembok.png").convert_alpha(), (20, 20)
)


class GameObject:
    def __init__(self, x, y, size, image=None):
        self.rect = pygame.Rect(x, y, size, size)
        self.image = image

    def draw(self, screen):
        screen.blit(self.image, self.rect)


class Player(GameObject):
    def __init__(self, x, y):
        super().__init__(x, y, 30, player1_img)

    def move(self, keys, speed, walls):
        dx = (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * speed
        self.rect.x += dx

        for wall in walls:
            if self.rect.colliderect(wall.rect):
                if dx > 0:
                    self.rect.right = wall.rect.left
                if dx < 0:
                    self.rect.left = wall.rect.right

        dy = (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * speed
        self.rect.y += dy

        for wall in walls:
            if self.rect.colliderect(wall.rect):
                if dy > 0:
                    self.rect.bottom = wall.rect.top
                if dy < 0:
                    self.rect.top = wall.rect.bottom

        self.rect.x = max(0, min(WIDTH - self.rect.width, self.rect.x))
        self.rect.y = max(0, min(HEIGHT - self.rect.height, self.rect.y))


class Item(GameObject):
    def __init__(self, x, y):
        super().__init__(x, y, 25, kunci_img)

    def respawn(self, walls, player):
        while True:
            self.rect.x = random.randint(0, WIDTH - self.rect.width)
            self.rect.y = random.randint(0, HEIGHT - self.rect.height)

            tabrak = any(self.rect.colliderect(w.rect) for w in walls)
            kena_player = self.rect.colliderect(player.rect)

            padding = 5
            dekat_tembok = any(
                self.rect.inflate(padding, padding).colliderect(w.rect)
                for w in walls
            )

            if not tabrak and not kena_player and not dekat_tembok:
                break


class Wall:
    def __init__(self, rect):
        self.rect = rect

    def draw(self, screen):
        for x in range(self.rect.x, self.rect.x + self.rect.width, 20):
            for y in range(self.rect.y, self.rect.y + self.rect.height, 20):
                screen.blit(tembok_img, (x, y))



level_data = {
    1: {"target": 5, "time": 20},
    2: {"target": 15, "time": 30},
    3: {"target": 25, "time": 60}
}

def get_walls(level):
    if level == 1:
        return [
            Wall(pygame.Rect(120, 0, 15, 160)),
            Wall(pygame.Rect(300, 200, 15, 150)),
            Wall(pygame.Rect(55, 160, 15, 120)),
            Wall(pygame.Rect(480, 150, 15, 160)),
            Wall(pygame.Rect(390, 60, 15, 200)),
            Wall(pygame.Rect(55, 330, 15, 75)),

            Wall(pygame.Rect(200, 205, 93, 15)),
            Wall(pygame.Rect(120, 150, 90, 15)),
            Wall(pygame.Rect(0, 100, 70, 15)),
            Wall(pygame.Rect(55, 270, 70, 15)),
        ]

    elif level == 2:
        return [
            Wall(pygame.Rect(100, 0, 10, 250)),
            Wall(pygame.Rect(200, 150, 10, 250)),
            Wall(pygame.Rect(300, 0, 10, 250)),
            Wall(pygame.Rect(400, 150, 10, 250)),
            Wall(pygame.Rect(500, 190, 20, 20)),
        ]

    elif level == 3:
        return [
            Wall(pygame.Rect(90, 0, 8, 200)),
            Wall(pygame.Rect(50, 300, 8, 80)),
            Wall(pygame.Rect(160, 150, 8, 200)),
            Wall(pygame.Rect(160, 0, 15, 80)),
            Wall(pygame.Rect(240, 0, 15, 200)),
            Wall(pygame.Rect(240, 300, 15, 80)),
            Wall(pygame.Rect(320, 150, 15, 200)),
            Wall(pygame.Rect(320, 0, 15, 80)),
            Wall(pygame.Rect(400, 0, 15, 200)),
            Wall(pygame.Rect(400, 300, 15, 80)),
            Wall(pygame.Rect(480, 150, 15, 200)),
            Wall(pygame.Rect(480, 0, 15, 80)),
            Wall(pygame.Rect(0, 190, 40, 15)),

            Wall(pygame.Rect(295, 260, 50, 15)),
            Wall(pygame.Rect(213, 120, 50, 15)),
            Wall(pygame.Rect(500, 190, 40, 15)),
            Wall(pygame.Rect(540, 300, 40, 15)),
            Wall(pygame.Rect(540, 80, 40, 15)),
        ]


player = Player(50, 50)
item = Item(100, 100)

level = 1
score = 0
speed = 3

walls = get_walls(level)
item.respawn(walls, player)

start_ticks = pygame.time.get_ticks()

clock = pygame.time.Clock()
running = True
game_over = False
win = False

while running:
    screen.fill(BLACK)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if not game_over and not win:
        target = level_data[level]["target"]
        time_limit = level_data[level]["time"]

        seconds = (pygame.time.get_ticks() - start_ticks) // 1000
        time_left = max(0, time_limit - seconds)

        if time_left == 0:
            game_over = True

        keys = pygame.key.get_pressed()
        player.move(keys, speed, walls)

        if player.rect.colliderect(item.rect):
            score += 1
            item.respawn(walls, player)

        if score >= target:
            level += 1
            speed += 1

            if level > 3:
                win = True
            else:
                walls = get_walls(level)
                player.rect.topleft = (50, 50)
                start_ticks = pygame.time.get_ticks()
                item.respawn(walls, player)

        player.draw(screen)
        item.draw(screen)

        for wall in walls:
            wall.draw(screen)

        screen.blit(font.render(f"Score: {score}/{target}", True, WHITE), (10, 10))
        screen.blit(font.render(f"Level: {level}", True, WHITE), (10, 40))
        screen.blit(font.render(f"Speed: {speed}", True, WHITE), (10, 70))
        screen.blit(font.render(f"Time: {time_left}", True, WHITE), (WIDTH-140, 10))

    else:
        text = big_font.render("KAMU MENANG!" if win else "WAKTU HABIS", True, GREEN)
        restart = font.render("Tekan R untuk ulang", True, WHITE)

        screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 40))
        screen.blit(restart, (WIDTH//2 - restart.get_width()//2, HEIGHT//2 + 20))

        keys = pygame.key.get_pressed()
        if keys[pygame.K_r]:
            level = 1
            score = 0
            speed = 3
            walls = get_walls(level)
            player.rect.topleft = (50, 50)
            start_ticks = pygame.time.get_ticks()
            game_over = False
            win = False
            item.respawn(walls, player)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()