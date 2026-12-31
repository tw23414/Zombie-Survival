import pygame
import random
import math
import asyncio

pygame.init()

view_width = 700
view_height = 700
world_width = 1600
world_height = 1600

screen = pygame.display.set_mode((view_width, view_height))
pygame.display.set_caption("Zombie Survival")

#player
player = pygame.Rect(800, 800, 30, 30)
player_speed = 3
lives = 5
damage_timer = 0
game_over = False

font = pygame.font.SysFont(None, 32)

rocks = [
    pygame.Rect(160, 180, 120, 100),
    pygame.Rect(520, 160, 130, 105),
    pygame.Rect(1040, 220, 140, 110),
    pygame.Rect(1320, 520, 135, 110),
    pygame.Rect(200, 680, 125, 100),
    pygame.Rect(1280, 1020, 140, 115),
    pygame.Rect(420, 1180, 145, 115),
    pygame.Rect(980, 1260, 135, 105),
     pygame.Rect(340, 290, 75, 65),
    pygame.Rect(820, 190, 80, 70),
    pygame.Rect(1240, 310, 70, 65),
    pygame.Rect(430, 520, 80, 65),
    pygame.Rect(1140, 640, 75, 70),
    pygame.Rect(260, 960, 80, 70),
    pygame.Rect(660, 1040, 75, 65),
    pygame.Rect(960, 1020, 80, 70),
    pygame.Rect(740, 1360, 85, 70),
    pygame.Rect(1360, 1320, 75, 65),

]

#assets
player_pic = pygame.image.load("assets/player.png").convert_alpha()
player_pic = pygame.transform.scale(player_pic, (player.width, player.height))
zombie_pic = pygame.image.load("assets/zombie.png").convert_alpha()
rock_pic = pygame.image.load("assets/rock.png").convert_alpha()
rock = [
    (r, pygame.transform.scale(rock_pic, (r.width, r.height)))
    for r in rocks
]

#buttons
restart_butt = pygame.Rect(270, 255, 150, 30)
quit_butt = pygame.Rect(270, 305, 150, 30)

def clamp(val,low, high):
    return max(low, min(val, high))

class Bullet:
    def __init__(self, x, y, angle):
        self.x = float(x)
        self.y = float(y)
        self.speed = 5
        self.vx = math.cos(angle) * self.speed
        self.vy = math.sin(angle) * self.speed
        self.rect = pygame.Rect(int(self.x), int(self.y), 6, 6)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.rect.topleft = (int(self.x), int(self.y))

    def draw(self, surface, cam_x, cam_y):
        pygame.draw.rect(surface, "yellow", self.rect.move(-cam_x, -cam_y))

bullets = []

spawn_timer = 0
spawn_delay = 40
min_spawn_dist = 300

def spawn_zombie(player_rect):
    while True:
        x = random.randint(0, world_width - 25)
        y = random.randint(0, world_height - 25)
        dx = x - player_rect.centerx
        dy = y - player_rect.centery

        if (dx ** 2 + dy ** 2) ** 0.5 >= min_spawn_dist:
            return Zombie(x, y)
        
#zombies
class Zombie:
    def __init__(self, x, y):
        self.speed = 2.5
        self.size = 25
        self.rect = pygame.Rect(x, y, self.size, self.size)

    def draw(self, surface, cam_x, cam_y):
        screen_rect = self.rect.move(-cam_x, -cam_y)
        screen.blit(zombie_pic, screen_rect)

    def move_towards(self, player_x, player_y):
        dx = player.centerx - self.rect.centerx
        dy = player.centery - self.rect.centery

        distance = (dx ** 2 + dy ** 2) ** 0.5

        if distance > 0:
            step_x = (dx / distance) * self.speed
            step_y = (dy / distance) * self.speed

            if -1 < step_x < 0:
                step_x = -1

            elif 0 < step_x < 1:
                step_x = 1

            if -1 < step_y < 0:
                step_y = -1

            elif 0 < step_y < 1:
                step_y = 1

            self.rect.x += int(step_x)
            self.rect.y += int(step_y)

    def push_apart(self, zombies):
        for other in zombies:
            if other is not self and self.rect.colliderect(other.rect):
                push_x = self.rect.centerx - other.rect.centerx
                push_y = self.rect.centery - other.rect.centery

                if push_x == 0 and push_y == 0:
                    push_x = random.choice([-1, 1])

                if push_x > 0:
                    self.rect.x += 3

                elif push_x < 0:
                    self.rect.x -= 3

                if push_y > 0:
                    self.rect.y += 3

                elif push_y < 0:
                    self.rect.y -= 3
                    
zombies = []

zombie_count = 25

for i in range(zombie_count):
    zombie = Zombie(
        random.randint(0, world_width - 25),
        random.randint(0,world_height - 25)
    )
    zombies.append(zombie)
        

clock = pygame.time.Clock()

async def main():
    global game_over, lives, spawn_timer, damage_timer

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not game_over:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    world_mouse_x = mouse_x + cam_x
                    world_mouse_y = mouse_y + cam_y
                    angle = math.atan2(
                        world_mouse_y - player.centery,
                        world_mouse_x - player.centerx
                    )
                    bullets.append(Bullet(player.centerx, player.centery, angle))

            if game_over:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if restart_butt.collidepoint(event.pos):
                        player.x = 800
                        player.y = 800
                        game_over = False
                        lives = 5
                        zombies.clear()
                        spawn_timer = 0
                        damage_timer = 0
                        bullets.clear()

                    if quit_butt.collidepoint(event.pos):
                        running = False
                    
        if not game_over:
            spawn_timer += 1
            if spawn_timer >= spawn_delay and len(zombies) < 30:
                zombies.append(spawn_zombie(player))
                spawn_timer = 0

            #keyboard
            keys = pygame.key.get_pressed()

            if keys[pygame.K_w]:
                player.y -= player_speed

            if keys[pygame.K_s]:
                player.y += player_speed

            if keys[pygame.K_a]:
                player.x -= player_speed

            if keys[pygame.K_d]:
                player.x += player_speed

            #camera
            player.x = clamp(player.x, 0, world_width - player.width)
            player.y = clamp(player.y, 0, world_height - player.height)

            cam_x = clamp(
                player.centerx - view_width // 2,
                0,
                world_width - view_width
            )
                
            cam_y = clamp(
                player.centery - view_height // 2,
                0,
                world_height - view_height
            )

            damage_timer = min(90, damage_timer + 1)

            if lives > 0:
                for zombie in zombies:
                    if zombie.rect.colliderect(player) and damage_timer >= 90:
                        lives -= 1
                        damage_timer = 0
                        break

            if lives <= 0 :
                game_over = True

        screen.fill((25, 55, 25))

        #drawing game
        boarder = pygame.Rect(-cam_x, -cam_y, world_width, world_height)
        pygame.draw.rect(screen, (140, 170, 140), boarder, 3)

        for r, rock_pic in rock:
            screen.blit(rock_pic, r.move(-cam_x, -cam_y).topleft)
        
        screen.blit(player_pic, player.move(-cam_x, -cam_y).topleft)
        
        for zombie in zombies:
            if not game_over:
                zombie.move_towards(player.x, player.y)
            zombie.push_apart(zombies)
            zombie.draw(screen, cam_x, cam_y)

        for bullet in bullets[:]:
            bullet.update()

            if not (0 <= bullet.rect.x <= world_width and 0  <= bullet.rect.y <= world_height):
                bullets.remove(bullet)
                continue
            hit_zombie = None
            for zombie in zombies:
                if bullet.rect.colliderect(zombie.rect):
                    hit_zombie = zombie
                    break
            if hit_zombie:
                zombies.remove(hit_zombie)
                bullets.remove(bullet)

            else:
                bullet.draw(screen, cam_x, cam_y)

        lives_text = font.render(f"Lives: {lives}", True, "white")
        screen.blit(lives_text, (15, 15))

        if game_over:
            dfont = pygame.font.SysFont(None, 50)
            dtext = dfont.render("GAME OVER", True, "white")
            screen.blit(dtext, (235, 200))
            
            rfont = pygame.font.SysFont(None, 35)
            rtext = rfont.render("RESTART", True, "white")
            screen.blit(rtext, (290, 260))

            qfont = pygame.font.SysFont(None, 35)
            qtext = qfont.render("QUIT", True, "white")
            screen.blit(qtext, (310, 310))

        pygame.display.flip()

        clock.tick(60)
        await asyncio.sleep(0)

    pygame.quit()

asyncio.run(main())
