import random
import sys

import pygame

# Game configuration
WIDTH, HEIGHT = 480, 640
GROUND_HEIGHT = 80
FPS = 60
GRAVITY = 0.45
JUMP_STRENGTH = -8.5
PIPE_SPEED = 3
PIPE_WIDTH = 70
PIPE_GAP = 170
PIPE_SPAWN_INTERVAL = 1400  # ms

# Colors
SKY = (135, 206, 250)
GROUND = (222, 184, 135)
PIPE = (34, 139, 34)
BIRD = (255, 215, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


class Bird:
    def __init__(self) -> None:
        self.x = WIDTH // 4
        self.y = HEIGHT // 2
        self.velocity = 0.0
        self.radius = 18

    def flap(self) -> None:
        self.velocity = JUMP_STRENGTH

    def update(self) -> None:
        self.velocity += GRAVITY
        self.y += self.velocity

    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.circle(screen, BIRD, (int(self.x), int(self.y)), self.radius)
        # Eye
        pygame.draw.circle(screen, WHITE, (int(self.x + 6), int(self.y - 5)), 4)
        pygame.draw.circle(screen, BLACK, (int(self.x + 7), int(self.y - 5)), 2)

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(
            int(self.x - self.radius),
            int(self.y - self.radius),
            self.radius * 2,
            self.radius * 2,
        )


class PipePair:
    def __init__(self, x: int) -> None:
        self.x = x
        self.passed = False
        gap_center = random.randint(160, HEIGHT - GROUND_HEIGHT - 160)
        self.top_height = gap_center - PIPE_GAP // 2
        self.bottom_y = gap_center + PIPE_GAP // 2

    def update(self) -> None:
        self.x -= PIPE_SPEED

    def draw(self, screen: pygame.Surface) -> None:
        top_rect = pygame.Rect(self.x, 0, PIPE_WIDTH, self.top_height)
        bottom_rect = pygame.Rect(
            self.x,
            self.bottom_y,
            PIPE_WIDTH,
            HEIGHT - GROUND_HEIGHT - self.bottom_y,
        )
        pygame.draw.rect(screen, PIPE, top_rect)
        pygame.draw.rect(screen, PIPE, bottom_rect)

        # Pipe lips
        pygame.draw.rect(screen, PIPE, (self.x - 4, self.top_height - 18, PIPE_WIDTH + 8, 18))
        pygame.draw.rect(screen, PIPE, (self.x - 4, self.bottom_y, PIPE_WIDTH + 8, 18))

    def collides_with(self, bird_rect: pygame.Rect) -> bool:
        top_rect = pygame.Rect(self.x, 0, PIPE_WIDTH, self.top_height)
        bottom_rect = pygame.Rect(
            self.x,
            self.bottom_y,
            PIPE_WIDTH,
            HEIGHT - GROUND_HEIGHT - self.bottom_y,
        )
        return bird_rect.colliderect(top_rect) or bird_rect.colliderect(bottom_rect)

    def is_offscreen(self) -> bool:
        return self.x + PIPE_WIDTH < 0


def draw_text(
    screen: pygame.Surface,
    text: str,
    size: int,
    x: int,
    y: int,
    color: tuple[int, int, int] = BLACK,
) -> None:
    font = pygame.font.SysFont("arial", size, bold=True)
    rendered = font.render(text, True, color)
    screen.blit(rendered, rendered.get_rect(center=(x, y)))


def reset_game() -> tuple[Bird, list[PipePair], int, bool]:
    return Bird(), [], 0, True


def main() -> None:
    pygame.init()
    pygame.display.set_caption("Flappy Bird (Python)")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    bird, pipes, score, running = reset_game()
    game_active = False
    last_pipe_spawn = pygame.time.get_ticks()

    while running:
        dt = clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_UP):
                    if not game_active:
                        bird, pipes, score, running = reset_game()
                        game_active = True
                        last_pipe_spawn = pygame.time.get_ticks()
                    bird.flap()
                elif event.key == pygame.K_r:
                    bird, pipes, score, running = reset_game()
                    game_active = False
                elif event.key == pygame.K_ESCAPE:
                    running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not game_active:
                    bird, pipes, score, running = reset_game()
                    game_active = True
                    last_pipe_spawn = pygame.time.get_ticks()
                bird.flap()

        if game_active:
            bird.update()

            now = pygame.time.get_ticks()
            if now - last_pipe_spawn >= PIPE_SPAWN_INTERVAL:
                pipes.append(PipePair(WIDTH + 20))
                last_pipe_spawn = now

            for pipe in pipes:
                pipe.update()
                if not pipe.passed and pipe.x + PIPE_WIDTH < bird.x:
                    score += 1
                    pipe.passed = True

            pipes = [pipe for pipe in pipes if not pipe.is_offscreen()]

            if bird.y + bird.radius >= HEIGHT - GROUND_HEIGHT:
                game_active = False
            if bird.y - bird.radius <= 0:
                game_active = False

            for pipe in pipes:
                if pipe.collides_with(bird.rect):
                    game_active = False
                    break

        screen.fill(SKY)
        for pipe in pipes:
            pipe.draw(screen)

        pygame.draw.rect(screen, GROUND, (0, HEIGHT - GROUND_HEIGHT, WIDTH, GROUND_HEIGHT))
        bird.draw(screen)

        draw_text(screen, f"Score: {score}", 32, WIDTH // 2, 40)

        if not game_active:
            if score == 0:
                draw_text(screen, "Press SPACE or Click to Start", 28, WIDTH // 2, HEIGHT // 2 - 20)
            else:
                draw_text(screen, "Game Over", 46, WIDTH // 2, HEIGHT // 2 - 40)
                draw_text(screen, "Press SPACE/Click to Play Again", 24, WIDTH // 2, HEIGHT // 2 + 10)
            draw_text(screen, "R: Reset  ESC: Quit", 22, WIDTH // 2, HEIGHT // 2 + 50)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
