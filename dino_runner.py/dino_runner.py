import pygame
import random
import os

# --- Settings ---
WIDTH, HEIGHT = 800, 300
FPS = 60
GROUND_Y = 230
GRAVITY = 0.9
JUMP_VELOCITY = -16
SPEED_START = 6
SPEED_MAX = 16
SPEED_ACCEL_EVERY = 150
CLOUD_SPAWN_EVERY = 120
OBSTACLE_SPAWN_MIN = 50
OBSTACLE_SPAWN_MAX = 110
FONT_NAME = "freesansbold.ttf"
HISCORE_FILE = "highscore.txt"

# --- Highscore helpers ---
def load_hiscore():
    try:
        with open(HISCORE_FILE, "r") as f:
            return int(f.read().strip())
    except:
        return 0

def save_hiscore(score):
    try:
        with open(HISCORE_FILE, "w") as f:
            f.write(str(int(score)))
    except:
        pass

# --- Player ---
class Player:
    def __init__(self):
        self.width = 50
        self.height = 50
        self.x = 60
        self.y = GROUND_Y - self.height
        self.vel_y = 0
        self.is_airborne = False
        self.ducking = False
        self.image = pygame.image.load("birdd.png").convert_alpha()
        self.image = pygame.transform.scale(self.image, (self.width, self.height))

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def jump(self, jump_sound):
        if not self.is_airborne:
            self.vel_y = JUMP_VELOCITY
            self.is_airborne = True
            self.ducking = False
            jump_sound.play()

    def update(self):
        self.vel_y += GRAVITY
        self.y += self.vel_y
        if self.y >= GROUND_Y - self.height:
            self.y = GROUND_Y - self.height
            self.vel_y = 0
            self.is_airborne = False

    def draw(self, surf):
        surf.blit(self.image, (self.x, self.y))

# --- Arrow Obstacle ---
class Arrow:
    def __init__(self, x, speed):
        self.image = pygame.image.load("tree.png").convert_alpha()
        self.image = pygame.transform.scale(self.image, (40, 40))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = random.choice([150, 180])
        self.speed = speed

    def update(self):
        self.rect.x -= self.speed

    def draw(self, surf):
        surf.blit(self.image, self.rect.topleft)

    def offscreen(self):
        return self.rect.right < 0

# --- Cloud ---
class Cloud:
    def __init__(self, x):
        self.image = pygame.image.load("cloudd.png").convert_alpha()
        self.image = pygame.transform.scale(self.image, (80, 70))
        self.x = x
        self.y = random.randint(30, 120)
        self.speed = random.uniform(0.6, 1.2)

    def update(self):
        self.x -= self.speed

    def draw(self, surf):
        surf.blit(self.image, (self.x, self.y))

    def offscreen(self):
        return self.x + self.image.get_width() < 0

# --- Main Game ---
def main():
    pygame.init()
    pygame.mixer.init()

    # Load sounds
    jump_sound = pygame.mixer.Sound("jump.wav")
    hit_sound = pygame.mixer.Sound("hit.wav")

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Dino Runner - Image Edition")
    clock = pygame.time.Clock()
    font = pygame.font.Font(FONT_NAME, 18)
    hiscore = load_hiscore()

    def draw_ground(offset):
        pygame.draw.line(screen, (180, 180, 180), (0, GROUND_Y), (WIDTH, GROUND_Y), 2)

    running = True
    while running:
        player = Player()
        obstacles = []
        clouds = [Cloud(200), Cloud(500)]
        score = 0
        speed = SPEED_START
        ground_scroll = 0
        spawn_timer = 0
        cloud_timer = 0
        alive = True

        while running and alive:
            dt = clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_SPACE, pygame.K_UP):
                        player.jump(jump_sound)
                    elif event.key == pygame.K_ESCAPE:
                        running = False
                elif event.type == pygame.KEYUP:
                    pass

            player.update()
            spawn_timer += 1
            cloud_timer += 1
            ground_scroll += speed * 0.6
            score += 0.15 * (speed / SPEED_START)

            if cloud_timer >= CLOUD_SPAWN_EVERY:
                cloud_timer = 0
                clouds.append(Cloud(WIDTH + 50))

            if spawn_timer >= random.randint(OBSTACLE_SPAWN_MIN, OBSTACLE_SPAWN_MAX):
                spawn_timer = 0
                obstacles.append(Arrow(WIDTH + 20, speed))

            for c in clouds[:]:
                c.update()
                if c.offscreen():
                    clouds.remove(c)

            for ob in obstacles[:]:
                ob.speed = speed
                ob.update()
                if ob.offscreen():
                    obstacles.remove(ob)

            speed = min(SPEED_MAX, SPEED_START + int(score // SPEED_ACCEL_EVERY))

            for ob in obstacles:
                if player.rect.colliderect(ob.rect):
                    hit_sound.play()
                    alive = False
                    break

            screen.fill((0, 0, 0))  # Black background
            for c in clouds:
                c.draw(screen)
            draw_ground(ground_scroll)
            player.draw(screen)
            for ob in obstacles:
                ob.draw(screen)

            score_text = font.render(f"HI {int(hiscore):05d}  {int(score):05d}", True, (255, 255, 255))
            screen.blit(score_text, (WIDTH-260, 10))

            pygame.display.flip()

        if score > hiscore:
            hiscore = int(score)
            save_hiscore(hiscore)

        if running:
            while True:
                dt = clock.tick(FPS)
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                        break
                    elif event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_SPACE, pygame.K_r, pygame.K_UP):
                            break
                        elif event.key == pygame.K_ESCAPE:
                            running = False
                            break
                else:
                    screen.fill((0, 0, 0))
                    t1 = pygame.font.Font(FONT_NAME, 28).render("Game Over", True, (255, 255, 255))
                    t2 = font.render("Press SPACE to retry  |  ESC to quit", True, (200, 200, 200))
                    t3 = font.render(f"Score: {int(score)}   HI: {int(hiscore)}", True, (200, 200, 200))
                    screen.blit(t1, (WIDTH//2 - t1.get_width()//2, HEIGHT//2 - 50))
                    screen.blit(t3, (WIDTH//2 - t3.get_width()//2, HEIGHT//2 - 10))
                    screen.blit(t2, (WIDTH//2 - t2.get_width()//2, HEIGHT//2 + 24))
                    pygame.display.flip()
                    continue
                break

    pygame.quit()

if __name__ == "__main__":
    main()
