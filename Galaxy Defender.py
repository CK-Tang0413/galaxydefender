import pygame
import random
import os

#Here using all Uppercase (Because those variable are usually fixed, won't change)
FPS = 60
WIDTH = 500
HEIGHT = 600

BLACK = (0,0,0)
WHITE = (255,255,255)
RED = (255,0,0)
GREEN = (0,255,0)
YELLOW = (255,255,0)

# Initialize pygame and create window
pygame.init()
pygame.mixer.init() #Initial the Audio
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("My First Game")
clock = pygame.time.Clock()

#Load Image
background_img = pygame.image.load(os.path.join("img", "Background.png")).convert()
Spaceship_img = pygame.image.load(os.path.join("img", "Spaceship.png")).convert()
Spaceship_mini_img = pygame.transform.scale(Spaceship_img, (28,28))
Spaceship_mini_img.set_colorkey(BLACK)
#Set the game Icon
pygame.display.set_icon(Spaceship_mini_img)
Bullet_img = pygame.image.load(os.path.join("img", "SpaceshipBullet.png")).convert()
Rock_imgs = []
for i in range(7) :
    Rock_imgs.append(pygame.image.load(os.path.join("img", f"rock{i}.png")).convert())

#Load the Explosion image and Spaceship Exlosion image
expl_anim = {}
expl_anim['large'] = []
expl_anim['small'] = []
expl_anim['player'] = []
for i in range(9):
    #Explosion Image
    expl_img = pygame.image.load(os.path.join("img", f"expl{i}.png")).convert()
    expl_img.set_colorkey(BLACK)
    expl_anim['large'].append(pygame.transform.scale(expl_img, (75, 75)))
    expl_anim['small'].append(pygame.transform.scale(expl_img, (30, 30)))

    #Spaceship Exlosion Image
    player_expl_img = pygame.image.load(os.path.join("img", f"player_expl{i}.png")).convert()
    player_expl_img.set_colorkey(BLACK)
    expl_anim['player'].append(expl_img)

power_imgs = {}
power_imgs['shield'] = pygame.image.load(os.path.join("img", "shield.png")).convert()
power_imgs['gun'] = pygame.image.load(os.path.join("img", "gun.png")).convert()


#Load the Audio
gun_audio = pygame.mixer.Sound(os.path.join("sound", "pow1.wav"))
shield_audio = pygame.mixer.Sound(os.path.join("sound", "pow0.wav"))
shoot_audio = pygame.mixer.Sound(os.path.join("sound", "shoot.wav"))
die_audio = pygame.mixer.Sound(os.path.join("sound", "rumble.ogg"))
shoot_audio.set_volume(0.4)
expl_audios = [
    pygame.mixer.Sound(os.path.join("sound", "expl0.wav")),
    pygame.mixer.Sound(os.path.join("sound", "expl1.wav"))
]
# Set all explosion sounds to same volume
for expl_sound in expl_audios:
    expl_sound.set_volume(0.8)

#Set the Background music
pygame.mixer.music.load(os.path.join("sound", "background.ogg"))
pygame.mixer.music.set_volume(0.4) #The volume value is from 0 to 1 only


#Import the font into the game (Here use arial, because most people computer will have this font)
font_name = pygame.font.match_font('arial')

#Draw Initial page (Starting page)
def draw_init():
    screen.blit(background_img, (0,0))
    draw_text(screen, 'Galaxy Defender!', 64, WIDTH/2, HEIGHT/4)
    draw_text(screen, 'Use ← → to move Spaceship', 22, WIDTH/2, HEIGHT/2)
    draw_text(screen, 'Press Spacebar to shoot~', 22, WIDTH/2, HEIGHT/2+40)
    draw_text(screen, 'Press any key to start the game!', 18, WIDTH/2, HEIGHT*3/4)
    pygame.display.update()

    #Do a loop to detect whether is any key is pressed
    waiting = True
    while waiting:
        clock.tick(FPS)
        for event in pygame.event.get(): 
            if event.type == pygame.QUIT:
                pygame.quit()
                return True
            elif event.type == pygame.KEYUP:
                waiting = False
                return False

#Write the text into game
def draw_text(surf, text, size, x, y):
    font = pygame.font.Font(font_name, size)
    #Here used for draw the text out, and must be True (Means use anti-aries, it mak the font more smooth)
    text_surface = font.render(text, True, WHITE) 
    text_rect = text_surface.get_rect()
    text_rect.centerx = x
    text_rect.top = y
    surf.blit(text_surface, text_rect)

#Add back rock when the rock got deleted
def new_rock():
    #Add rock back if shoot by the spaceship
    r = Rock()
    all_sprites.add(r)
    rocks.add(r)

#Draw HP Bar
def draw_HP_bar(surf, hp, x, y):
    #Set the HP Bar value
    if hp < 0:
        hp = 0
    BAR_LENGTH = 100
    BAR_HEIGHT = 10
    fill = (hp/100)*BAR_LENGTH

    #Set the HP Bar Outline
    outline_rect = pygame.Rect(x, y, BAR_LENGTH, BAR_HEIGHT)
    fill_rect = pygame.Rect(x, y, fill, BAR_HEIGHT)

    #Draw out the HP Bar and it outline
    pygame.draw.rect(surf, GREEN, fill_rect)
    pygame.draw.rect(surf, WHITE, outline_rect, 2)

#Draw lives icon
def draw_lives(surf, lives, img, x, y):
    for i in range(lives):
        img_rect = img.get_rect()
        img_rect.x = x + 32 * i #The pus 30 times i is because we need to separate those mini icon, if not they will stack up together
        img_rect.y = y
        surf.blit(img, img_rect)

class Player(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.transform.scale(Spaceship_img, (60,58))
        self.image.set_colorkey(BLACK)  
        self.rect = self.image.get_rect()
        #Here set a radius because we changed to collide circle, and the value is based on the width of the object and divide by two
        self.radius = 25 
        # pygame.draw.circle(self.image, RED, self.rect.center, self.radius) This just for testing
        self.rect.centerx = WIDTH/2
        self.rect.bottom = HEIGHT-20
        self.speedx = 8
        self.hp = 100
        self.lives = 3
        self.hidden = False
        self.hide_time = 0
        self.gun = 1
        self.gun_time = 0

    def update(self):
        #To ensure the gun won't always be level 2, and turn it back to level 1 after 5 seconds
        now = pygame.time.get_ticks()
        if self.gun > 1 and now - self.gun_time > 5000:
            self.gun = 1
            self.gun_time = now

        #Determine whehter need to display the spaceship again
        if self.hidden and now - self.hide_time > 1000:
            self.hidden = False
            self.rect.centerx = WIDTH/2
            self.rect.bottom = HEIGHT-20

        key_pressed = pygame.key.get_pressed() #This will return a list of Boolean
        if key_pressed[pygame.K_RIGHT]:
            self.rect.x += self.speedx
        if key_pressed[pygame.K_LEFT]:
            self.rect.x -= self.speedx

        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
        if self.rect.left < 0:
            self.rect.left = 0

    def shoot(self):
        #Need to make it can't shoot when the player die
        if not(self.hidden):
            #To determine the gun level
            if self.gun == 1:
                bullet = Bullet(self.rect.centerx, self.rect.top)
                all_sprites.add(bullet)
                bullets.add(bullet)
                shoot_audio.play()
            elif self.gun >= 2:
                bullet1 = Bullet(self.rect.left, self.rect.centery)
                bullet2 = Bullet(self.rect.right, self.rect.centery)
                all_sprites.add(bullet1)
                all_sprites.add(bullet2)
                bullets.add(bullet1)
                bullets.add(bullet2)
                shoot_audio.play()



    def hide(self):
        self.hidden = True
        self.hide_time = pygame.time.get_ticks()
        self.rect.center = (WIDTH/2, HEIGHT+500)

    def gunup(self):
        self.gun += 1
        self.gun_time = pygame.time.get_ticks()

class Rock(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.image_ori = random.choice(Rock_imgs)
        self.image = self.image_ori.copy()
        self.image_ori.set_colorkey(BLACK)
        self.rect = self.image.get_rect() 
        self.radius = int(self.rect.width *0.85 /2)
        self.rect.x = random.randrange(0, WIDTH-self.rect.width)
        self.rect.y = random.randrange(-100, -40)
        self.speedy = random.randrange(2, 10)
        self.speedx = random.randrange(-3, 3)
        self.total_degree = 0 
        self.rot_degree = random.randrange(-3, 3)

    #Rock Animation (Need revision this part, very hard to understand)
    def rotate(self):
        #We need to define how many degree the rock will rotate
        self.total_degree += self.rot_degree
        self.total_degree = self.total_degree % 360 #To prevent it rotate 360, so it look like did not rotate before
        self.image = pygame.transform.rotate(self.image_ori, self.total_degree)
        center = self.rect.center
        self.rect = self.image.get_rect()
        self.rect.center = center

    def update(self):
        self.rotate()
        self.rect.y += self.speedy
        self.rect.x += self.speedx

        if self.rect.top > HEIGHT or self.rect.left > WIDTH or self.rect.right < 0:
            self.rect.x = random.randrange(0, WIDTH-self.rect.width)
            self.rect.y = random.randrange(-100, -40)
            self.speedy = random.randrange(2, 10)
            self.speedx = random.randrange(-3, 3)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.transform.scale(Bullet_img, (35,40))
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speedy = -10

    def update(self):
        self.rect.y += self.speedy
        if self.rect.bottom < 0:
            self.kill()

class Power(pygame.sprite.Sprite):
    def __init__(self, center):
        pygame.sprite.Sprite.__init__(self)
        self.type = random.choice(['shield', 'gun'])
        self.image = power_imgs[self.type]
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.rect.center = center
        self.speedy = 3

    def update(self):
        self.rect.y += self.speedy
        if self.rect.top > HEIGHT:
            self.kill()

#need to revision for this part, how to load the explosion animation      
class Explosion(pygame.sprite.Sprite):
    def __init__(self, center, size):
        pygame.sprite.Sprite.__init__(self)
        self.size = size
        self.image = expl_anim[self.size][0]
        self.rect = self.image.get_rect()
        self.rect.center = center
        self.frame = 0
        self.last_update = pygame.time.get_ticks()
        self.frame_rate = 50

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.last_update > self.frame_rate:
            self.last_update = now
            self.frame += 1
            if self.frame == len(expl_anim[self.size]):
                self.kill()
            else:
                self.image = expl_anim[self.size][self.frame]
                center = self.rect.center
                self.rect = self.image.get_rect() 
                self.rect.center = center
        
#Play the background music (The value mean how many time it loop the music, -1 means forever)
pygame.mixer.music.play(-1)

#Show the initial page and decide when start the game
show_init = True
running = True
#Create loop for the window (Make it appear for longer time)
while running:
    if show_init:
        close = draw_init()
        if close:
            break
        show_init = False
        all_sprites = pygame.sprite.Group()
        rocks = pygame.sprite.Group()
        bullets = pygame.sprite.Group()
        powers = pygame.sprite.Group()
        player = Player()
        all_sprites.add(player)
        for i in range(8):
            new_rock()
        score = 0

    clock.tick(FPS) #This is the FPS (Frame per second)

    #Get input
    for event in pygame.event.get(): #This will return a list that list out all the event we perform (Including keyboard, mouse)
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                player.shoot()

    #Update Game
    all_sprites.update()
    #Used to detect is the bullet shoot the rock, if yes then delete both
    hits = pygame.sprite.groupcollide(rocks, bullets, True, True) 
    for hit in hits:
        #Display the explode audio
        random.choice(expl_audios).play()
        #Score System
        score += hit.radius
        #Display the explosion animation
        expl = Explosion(hit.rect.center, 'large')
        all_sprites.add(expl)
        if random.random() > 0.95: #The 0.1 means we make it 90% chance will drop the power when the player shoot the rock (only 0 to 1)
            pow = Power(hit.rect.center)
            all_sprites.add(pow)
            powers.add(pow)

        new_rock()

    #The collide_circle will be more percise cause it detect whether two object collide by circle those object, instead of rectagle them
    hits = pygame.sprite.spritecollide(player, rocks, True, pygame.sprite.collide_circle)
    for hit in hits:
        new_rock()
        #HP system
        player.hp -= hit.radius
        expl = Explosion(hit.rect.center, 'small')
        all_sprites.add(expl)
        if player.hp <= 0:
            #Load the spaceship explosion image
            death_expl = Explosion(player.rect.center, 'player')
            all_sprites.add(death_expl)
            die_audio.play()

            #Check how many lives the player left
            player.lives -= 1
            player.hp = 100
            player.hide()

    #Determine whether the spaceship hit with the power
    hits = pygame.sprite.spritecollide(player, powers, True)
    for hit in hits:
        if hit.type == 'shield':
            player.hp += 20
            if player.hp > 100:
                player.hp = 100
            shield_audio.play()
        elif hit.type == 'gun':
            player.gunup()
            gun_audio.play()

        
    if player.lives == 0 and not(death_expl.alive()):
        show_init = True

    #Display Screen
    screen.fill(BLACK) #This set the color .fill((R,G,B))
    screen.blit(background_img, (0,0))
    all_sprites.draw(screen)
    draw_text(screen, str(score), 18, WIDTH/2, 10)
    draw_HP_bar(screen, player.hp, 5, 10)
    draw_lives(screen, player.lives, Spaceship_mini_img, WIDTH-100, 15)
    pygame.display.update()

pygame.quit()