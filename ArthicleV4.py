
from pygame import Rect
import pgzrun
import math
import random

WIDTH = 720
HEIGHT = 480
TITLE = "Mini Platformer"

BGM = "bgm"
SOUND_STEP = "step"
SOUND_HIT = "hit"

GRAVITY = 500



class Player:
    def __init__(self):
        self.x = 80
        self.y = HEIGHT - 60
        self.vx = 0
        self.vy = 0
        self.on_ground = False
        self.frame = 0
        self.timer = 0
        self.color = "dodgerblue"
        self.rect = Rect(self.x - 12, self.y - 20, 24, 40)
        self.health = 3

    def apply_physics(self, dt):
        self.vy += GRAVITY * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.rect.topleft = (self.x - 12, self.y - 20)

    def update_animation(self, dt):
        moving = abs(self.vx) > 1 or not self.on_ground
        self.timer += dt * (8 if moving else 3)
        if self.timer >= 1:
            self.frame = (self.frame + 1) % 4
            self.timer = 0

    def draw(self, screen):
        screen.draw.filled_rect(self.rect, self.color)
        ex = self.x + int(4 * math.cos(self.frame * 0.6))
        ey = self.y - 8
        screen.draw.filled_circle((ex, ey), 3, "white")
        screen.draw.filled_circle((ex, ey), 1, "black")



class Enemy:
    def __init__(self, x, y, left_bound, right_bound):
        self.x = x
        self.y = y
        self.left = left_bound
        self.right = right_bound
        self.speed = random.choice([40, 60, 80])
        self.direction = 1
        self.frame = 0
        self.timer = 0
        self.rect = Rect(self.x - 12, self.y - 16, 24, 32)
        self.color = "orangered"

    def update(self, dt):
        self.x += self.speed * self.direction * dt

        if self.x < self.left:
            self.x = self.left
            self.direction = 1
        if self.x > self.right:
            self.x = self.right
            self.direction = -1

        self.rect.topleft = (self.x - 12, self.y - 16)

        self.timer += dt * 6
        if self.timer >= 1:
            self.frame = (self.frame + 1) % 4
            self.timer = 0

    def draw(self, screen):
        r = 14
        screen.draw.filled_circle((self.x, self.y), r, self.color)
        ex = self.x + int(4 * math.cos(self.frame * 0.6))
        ey = self.y - 6
        screen.draw.filled_circle((ex, ey), 3, "white")
        screen.draw.filled_circle((ex, ey), 1, "black")




platforms = [
    Rect(0, HEIGHT - 20, WIDTH, 20),
    Rect(120, HEIGHT - 120, 160, 16),
    Rect(320, HEIGHT - 200, 160, 16),
    Rect(520, HEIGHT - 300, 160, 16),
]

player = Player()

enemies = [
    Enemy(200, HEIGHT - 140, 140, 260),
    Enemy(380, HEIGHT - 220, 320, 440),
    Enemy(600, HEIGHT - 320, 520, 660),
]

menu_active = True
music_on = True

btn_start = Rect(260, 180, 200, 40)
btn_music = Rect(260, 240, 200, 40)
btn_quit = Rect(260, 300, 200, 40)




def start_game():
    global menu_active, player
    menu_active = False
    player = Player()   # recria o player corretamente

    # música
    if music_on:
        try:
            music.play(BGM)
        except:
            pass


def toggle_music():
    global music_on
    music_on = not music_on

    try:
        if music_on:
            music.unpause()
        else:
            music.pause()
    except:
        pass




def update(dt):
    global menu_active


    if menu_active:
        return


    player.vx = 0
    if keyboard.left:
        player.vx = -160
    if keyboard.right:
        player.vx = 160

    if keyboard.space and player.on_ground:
        player.vy = -300
        player.on_ground = False
        try:
            sounds[SOUND_STEP].play()
        except:
            pass


    player.apply_physics(dt)


    player.on_ground = False
    for p in platforms:
        if player.rect.colliderect(p):
            if player.vy > 0 and player.rect.bottom <= p.top + 20:
                player.y = p.top + 20
                player.vy = 0
                player.on_ground = True
                player.rect.topleft = (player.x - 12, player.y - 20)

    player.update_animation(dt)


    for e in enemies:
        e.update(dt)
        if player.rect.colliderect(e.rect):
            player.health -= 1
            try:
                sounds[SOUND_HIT].play()
            except:
                pass

            player.x -= 30
            player.y -= 10
            player.vy = -120
            player.rect.topleft = (player.x - 12, player.y - 20)

            player.health = max(0, player.health)


    if player.health <= 0:
        menu_active = True
        try:
            music.stop()
        except:
            pass




def draw():
    screen.clear()
    screen.draw.text(TITLE, (8, 8), fontsize=20, color="white")

    if menu_active:

        screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT), (25, 30, 40))

        screen.draw.text("MAIN MENU", center=(WIDTH//2, 120),
                         fontsize=36, color="white")


        screen.draw.filled_rect(btn_start, (80, 80, 80))
        screen.draw.text("Start", center=btn_start.center,
                         fontsize=26, color="white")


        screen.draw.filled_rect(btn_music, (80, 80, 80))
        screen.draw.text(
            f"Music: {'On' if music_on else 'Off'}",
            center=btn_music.center, fontsize=20, color="white"
        )


        screen.draw.filled_rect(btn_quit, (120, 40, 40))
        screen.draw.text("Quit", center=btn_quit.center,
        fontsize=20, color="white")
        return


    screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT), (100, 160, 220))


    for p in platforms:
        screen.draw.filled_rect(p, (80, 40, 20))


    for e in enemies:
        e.draw(screen)


    player.draw(screen)


    screen.draw.text(f"Health: {player.health}",
    (10, HEIGHT - 28), fontsize=20, color="white")



def on_mouse_down(pos):
    global menu_active
    if menu_active:
        if btn_start.collidepoint(pos):
            start_game()
        elif btn_music.collidepoint(pos):
            toggle_music()
        elif btn_quit.collidepoint(pos):
            quit()


pgzrun.go()
