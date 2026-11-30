# Piano Tiles - CHE 120 group project
# Based on pyGuru's "Piano Tiles Clone with pygame" tutorial, played with the arrow keys.
#
# GROUP MEMBERS
#   Darius Malich (DM)       GitHub: dmalich6-byte   window and screens
#   Auon Tippu (AT)          GitHub: AuonT           tiles
#   Gurmanpal Banwait (GB)   GitHub: gurmy-b         arrow keys and score
#   Harmanpal Banwait (HB)   GitHub: hbanwait120     sound and effects
#
# HOW TO USE THIS FILE
# - Each member only adds code inside their own labelled section.
# - Put big chunks of code in functions/classes in your section and just CALL them in the loop.
#   Fewer changed lines in main.py = fewer merge conflicts.
# - Don't rename the shared variables below without telling the group.
#gurm
import json
import random
import pygame
from threading import Thread

from pygame.transform import rotate

pygame.init()

# =============================================================================
# SETTINGS (Darius) - shared numbers everyone uses
# =============================================================================
SCREEN = WIDTH, HEIGHT = 600, 700
TILE_WIDTH = WIDTH // 4
TILE_HEIGHT = 130
FPS = 30

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (75, 75, 75)
BLUE = (30, 144, 255)

# Arrow keys -> column number (0 = far left, 3 = far right)
KEY_TO_COLUMN = {
    pygame.K_LEFT: 0,
    pygame.K_DOWN: 1,
    pygame.K_UP: 2,
    pygame.K_RIGHT: 3,
}

win = pygame.display.set_mode(SCREEN)
pygame.display.set_caption("Piano Tiles")
clock = pygame.time.Clock()

# =============================================================================
# IMAGES & FONTS (Darius)
# =============================================================================
# Load Assets/ images and Fonts/ here (Part 1 and Part 5)
background = pygame.image.load("Assets/bg.png")
background2 = pygame.image.load("Assets/bg2.png")
red_overlay = pygame.image.load("Assets/red overlay.png")
background = pygame.transform.scale(background, (WIDTH, HEIGHT))
title = pygame.image.load("Assets/title.png")

pygame.font.init()

title_font = pygame.font.Font("Alternity-8w7j.ttf", 60)
text_font = pygame.font.Font("Futura condensed.ttf", 30)
text_font2 = pygame.font.Font("Marker Felt.ttf", 30)

piano_img = pygame.image.load('Assets/piano.png')
piano_img = pygame.transform.scale(piano_img, (212, 212))

start_img = pygame.image.load('Assets/start.png')
start_img = pygame.transform.scale(start_img, (120, 40))
start_rect = start_img.get_rect(center=(WIDTH//2, HEIGHT-80))

# =============================================================================
# SOUNDS & NOTES (Harmanpal)
# =============================================================================
# Load notes.json, buzzer sound and background music here (Part 4)
buzzer_sound = pygame.mixer.Sound("Sounds/piano-buzzer.mp3") 
pygame.mixer.music.load("Sounds/piano_bgmusic.mp3")
pygame.mixer.music.set_volume(0.5)  #This sets the volume of the background music to a value from 0-1
pygame.mixer.music.play(-1)  #This causes the bg music to loop infinetly until the game is closed
overlay_counter = 0
close_img = pygame.image.load('Assets/closeBtn.png')
replay_img = pygame.image.load('Assets/replay.png')
sound_on_img = pygame.image.load('Assets/soundOnBtn.png')
sound_off_img = pygame.image.load('Assets/soundOffBtn.png')

class Square(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        size = random.randint(10,30)
        self.surface = pygame.Surface((size, size))
        self.surface.fill(random.choice([WHITE, GRAY, BLUE]))
        self.surface.set_alpha(120)
        self.rect = self.surface.get_rect(center=(random.randint(0, WIDTH), -size))
        self.fall_speed = random.randint(2, 5)
        self.angle = 0
        self.spin = ([-3, -2, 2, 3])
def update(self):
    self.rect.y += self.fall_speed
    self.angle += self.spin
    if self.rect.top > HEIGHT:
        self.kill()
        return
    rotated_surface = pygame.transform.rotate(self.surface, self.angle)
    win.blit(rotated_surface, rotated_surface.get_rect(center=self.rect.center))

class Counter:
    def __init__(self):
        self.reset()
    def reset(self):
        self.count = 3
        self.last_tick = None
    def update(self):
        now = pygame.time.get_ticks()
        if self.last_tick is None:
            self.last_tick = now
        if self.count > 0 and now - self.last_tick >= 1000:
            self.count -= 1
            self.last_tick = now
        if self.count > 0:
            img = title_font.render(str(self.count), True, WHITE)
            win.blit(img, img.get_rect(center=(WIDTH//2, HEIGHT//2)))
time_counter = Counter()

class Text(pygame.sprite.Sprite):
    def __init__(self, x, y, text, colour):
        super(). __init__()
        self.image = text_font.render(text, True, colour)
        self.rect = self.image.get_rect(center= center)
        self.alpha = 255
    def update(self):
        self.rect.y -= 4
        self.alpha -= 12
        if self.alpha <= 0:
            self.kill()
            return
        self.image.set_alpha(self.alpha)
        win.blit(self.image, self.rect)



# =============================================================================
# GROUPS (Auon + Harmanpal)
# =============================================================================
tile_group = pygame.sprite.Group()     # Auon
text_group = pygame.sprite.Group()     # Harmanpal ("+1" pop-ups)
square_group = pygame.sprite.Group()   # Harmanpal (background squares)


# =============================================================================
# SHARED GAME VARIABLES - everyone reads these, don't rename them
# =============================================================================
score = 0
high_score = 0
speed = 0

home_page = True
game_page = False
game_over = False
sound_on = True


# =============================================================================
# FUNCTIONS
def play_buzzer():
    if not sound_on:
        return
    buzzer_sound.play()
# =============================================================================

# --- Auon Tippu (AT): tiles ---
class Tile(pygame.sprite.Sprite): #creates an object called tile that is a sprite and everything below is a function that is part of the tile class
    def __init__(self, x, y, win): # __init__ runs whenever a new tile is created x and y are the coordinates of the tile and win is the window that the tile will be drawn on
        super().__init__() #this runs the pygame setup first so that the tile can be drawn on the window
        self.win = win #saves the window that the tile will be drawn on
        self.color = BLACK #sets the color of the tile to black
        self.alive = True #sets the tile to be alive aka not hit yet

        self.surface = pygame.Surface((TILE_WIDTH, TILE_HEIGHT), pygame.SRCALPHA) #makes a blank rectangle that is the size of the tile
        self.rect = self.surface.get_rect() #rect stores the position of the tile, later moving the tile will self.recy.y
        self.rect.x = x #sets the x position of the tile to the x that was passed in
        self.rect.y = y #sets the y position of the tile to the y that was passed in

    def update(self, speed): #defines the speed of the tile and moves it down the screen
        self.rect.y += speed #it moves the tiles down by speed pixels every frame
        if self.rect.top >= HEIGHT: #checks to see if the tile has moved off the bottom of the screen.
            self.kill() #if its off the screen it kills itself.

        self.surface.fill((0, 0, 0, 0)) #clears the tile canvas before redrawing it
        if self.alive:
            pygame.draw.rect(self.surface, self.color, (0, 0, TILE_WIDTH, TILE_HEIGHT), border_radius=10) #draws the tile on the canvas with rounding the corners
            pygame.draw.rect(self.surface, BLUE, (0, 0, TILE_WIDTH, TILE_HEIGHT), 3, border_radius=8) #draws the blue outline of the tile on the canvas with rounding the corners
        else:
            pygame.draw.rect(self.surface, GRAY, (0, 0, TILE_WIDTH, TILE_HEIGHT), border_radius=8) #a hit tile becomes gray and the blue outline is removed

        self.win.blit(self.surface, self.rect) #blit stamps the tile canvas onto the window at the position of the tile

def get_speed(score): #returns the speed of the tiles based on the score
        return min(200 + 5 * score, 600) #means start at 200 and increase by 5 for every score but max out at 600

def add_new_tile(): #adds a new tile to the game
    if len(tile_group) == 0: #if there are no tiles on the screen, the new tile will be placed just above the screen
        y = -TILE_HEIGHT #if there are no tiles on the screen, the new tile will be placed just above the screen
        last_column = -1 #last column is set to -1 so that the first tile can be placed in any column
    else:
        last = tile_group.sprites()[-1] #gets the last tile that was added to the game
        y = last.rect.top - TILE_HEIGHT #the new tile will be placed just above the last tile
        last_column = last.rect.x // TILE_WIDTH #gets the column of the last tile that was added to the game

    column = random.randint(0, 3) #randomly chooses a column for the new tile to be placed in
    while column == last_column:
        column = random.randint(0, 3)

    tile_group.add(Tile(column * TILE_WIDTH, y, win))
def get_lowest_tile(tile_group): #returns the lowest tile that is still alive
    lowest = None #nothing found yet
    for tile in tile_group: #goes through every tile one at a time.
        if tile.alive: #skips the tiles that we already hit
            if lowest is None or tile.rect.y > lowest.rect.y: #If we haven’t picked one yet, or this tile is lower down than the one we picked
                lowest = tile
    return lowest



# --- Gurmanpal Banwait (GB): arrow keys and score ---
# =====================  BLUEPRINT FOR GURMANPAL BANWAIT (GB)  =====================
# Fill in each STEP below in order. The hints tell you WHAT to use,
# you write the actual code. Run `python main.py` after every step.
#
# How to test: temporarily set game_page = True (SHARED GAME VARIABLES),
# run the game and press the arrow keys. Set it back to False before pushing.
#
# Things you can use (already written by others):
#   KEY_TO_COLUMN          dictionary: arrow key -> column number 0-3 (SETTINGS, top of file)
#   get_lowest_tile(...)   Auon's function: gives the tile to hit next, or None
#   tile.alive             True = not hit yet, False = hit (turns grey)
#   tile.rect.x            the tile's x position in pixels
#   TILE_WIDTH             width of one column in pixels (72)
#   score, high_score, game_over   shared variables
# =====================================================================

# STEP A: make a font for the score text (only once, so it goes here, NOT in the loop).
#   Hint: pygame.font.SysFont(None, 32) makes a basic font at size 32.
#   Save it in a variable, for example called score_font.
score_font = pygame.font.SysFont(None, 32)

def handle_arrow_key(key):
    global score, high_score, game_over
    pressed_column = KEY_TO_COLUMN[key]
    target_tile = get_lowest_tile(tile_group)
    if target_tile is None:
        return
    target_column = target_tile.rect.x//TILE_WIDTH
    if pressed_column == target_column:
        target_tile.alive = False
        score += 1
        text_group.add(Text("+1", target_tile.rect.center))
        if score > high_score:
            high_score = score
            # Harmanpal: play note and +1 here
            note = notes_lists[notes_counts]
            th = Thread(target=play_note, args=(note, f'Sounds/{note}.ogg'))
            th.start()
            th.join()
            notes_count = (notes_count + 1) % len(notes_lists)
            num_tiles += 1
    else:
        game_over = True
        # Harmanpal: buzzer here
        if game_over == True:
            buzzer_sound.play()
            game_over = True
    # This runs every time the player presses an arrow key.
    # `key` tells you WHICH arrow was pressed (pygame.K_LEFT, K_DOWN, K_UP or K_RIGHT).

    # STEP 1: You're going to CHANGE score, high_score and game_over in here.
    #   Hint: Python needs one line starting with the word `global` followed by those 3 names.

    # STEP 2: Turn the key into a column number (0, 1, 2 or 3).
    #   Hint: look `key` up in the KEY_TO_COLUMN dictionary, like dictionary[key].
    #   Save it in a variable, for example pressed_column.

    # STEP 3: Get the tile the player is supposed to hit right now.
    #   Hint: Auon's get_lowest_tile function. It needs tile_group passed in.
    #   Save it in a variable, for example target.

    # STEP 4: If there's no tile to hit (target is None), stop here.
    #   Hint: an `if` with `return` inside it ends the function early.

    # STEP 5: Work out which column the target tile is in.
    #   Hint: divide the tile's x position by TILE_WIDTH using // (whole-number division).
    #   Save it in a variable, for example target_column.

    # STEP 6: Compare pressed_column and target_column with if / else.
    #   If they MATCH (right key):
    #     - mark the target tile as hit   (Hint: its alive attribute)
    #     - add 1 to score                (Hint: += )
    #     - if score is now bigger than high_score, make high_score equal score
    #     - add this comment for Harmanpal:  # Harmanpal: play note and +1 here
    #   If they DON'T match (wrong key):
    #     - end the game                  (Hint: game_over)
    #     - add this comment for Harmanpal:  # Harmanpal: buzzer here

       # delete this line once you've written your steps above

# When it works:
#   - right arrow on the right column -> tile turns grey, score goes up
#   - wrong arrow -> game ends
#   - pressing keys on the home page or after game over does nothing (see STEP 7 in the loop)


# --- Harmanpal Banwait (HB): sound and effects ---
def play_note(notePath):
    if not sound_on:
        return
    pygame.mixer.Sound(notePath).play()

with open('notes.json') as file: #This calls upon/opens the json file containing the lists
    notes_dict = json.load(file) #This creates a dictionary which stores the lists which contain song keys
notes_lists = notes_dict['1'] #This creates a variable which calls upon a certain list from the previous dictionary
notes_counts = 0
pygame.mixer.set_num_channels(len(notes_lists)) #This sets the number of channels to the length of the list so that all notes can be played at once




# --- Darius Malich (DM): screens ---
def draw_home_page():
    win.blit(background, (0, 0))

    # Draw piano image
<<<<<<< HEAD
    win.blit(piano_img, (WIDTH//2, 100))
=======
    win.blit(piano_img, (WIDTH//2 - piano_img.get_width() // 2, 100))
>>>>>>> 285141666d59a11df7d7c396966f689bc1522b80

    # Draw title
    title = title_font.render("Piano Tiles", True, BLACK)
<<<<<<< HEAD
    win.blit(title, (WIDTH//2, 300))
=======
    win.blit(title, (WIDTH//2 - title.get_width() // 2, 30))
>>>>>>> 285141666d59a11df7d7c396966f689bc1522b80

    # Draw instructions
    start_text = text_font.render("Press SPACE to start", True, BLACK)
<<<<<<< HEAD
    win.blit(start_text, (WIDTH//2, 250))
=======
    win.blit(start_text, (WIDTH//2 - start_text.get_width() // 2, 400))
>>>>>>> 285141666d59a11df7d7c396966f689bc1522b80

def draw_game_over(): 
    win.blit(background, (0, 0))

    game_over_text = title_font.render("Game Over", True, BLACK)
    win.blit(game_over_text, (100, 40))

    replay = title_font.render("Replay?", True, BLACK)
    win.blit(replay, (200, 300))


def reset_game():
    
    global score, speed, game_over, home_page, game_page

    score = 0
    speed = 0
    game_over = False

    tile_group.empty()

    home_page = False
    game_page = True




# =============================================================================
# MAIN GAME LOOP (Darius owns the structure; others add ONE-LINE calls)
# =============================================================================
running = True
while running:

    # ---------- EVENTS ----------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_q):
                running = False

            # Darius: SPACE starts the game from the home page
            if event.key == pygame.K_SPACE:
                running == True
                home_page = False
                game_page = True

            # Darius: R replays after game over
            if event.key == pygame.K_r:
                reset_game()

            # Harmanpal: M toggles sound
            if event.key == pygame.K_m:
                sound_on = not sound_on
                if sound_on:
                    pygame.mixer.music.unpause()
                else:
                    pygame.mixer.music.pause()
            # Gurmanpal, STEP 7: call handle_arrow_key here, but ONLY when ALL of these are true:
            #   - the key is an arrow key        (Hint: event.key in KEY_TO_COLUMN)
            #   - the game page is showing       (Hint: game_page)
            #   - the game is NOT over           (Hint: not game_over)
            #   - later: the 3-2-1 countdown is finished (ask Harmanpal what to check)
            # Hint: ONE `if` line with `and` between the conditions, then call the
            # function on the next line and give it event.key
            if event.key in KEY_TO_COLUMN and game_page and not game_over and time_counter.count == 0:
                handle_arrow_key(event.key)
    


    # ---------- DRAW BACKGROUND ----------
    win.blit(background, (0, 0))   # Darius: replace with the background image
    # Harmanpal: update the falling background squares here
    if random.random() < 0.05:
        square_group.add(Square())
    square_group.update()  
    

    # ---------- HOME PAGE (Darius) ----------
    if home_page:
        draw_home_page()

    # ---------- GAME PAGE ----------
    if game_page:
        # Harmanpal: 3-2-1 countdown
        if game_over:
            time_counter.reset()
        else:
            time_counter.update()
        

            
            
           




        # Auon: move tiles, spawn new tiles, check if a tile reached the bottom
        if len(tile_group) == 0:
            add_new_tile() #when the game starts and there are no tiles yet this makes the new one.
        for tile in tile_group: #for every tile that there is it moves it down, the tile class is being used here.
            tile.update(speed)
            if tile.alive and tile.rect.bottom >= HEIGHT and not game_over: #if the tile wasn't hit and hits the bottom turns the tile red and ends the game.
                tile.color = (255, 0, 0)
                game_over = True
        if tile_group.sprites()[-1].rect.top + speed >= 0: #if the new tile is about to slide onto the screen add a new tile right above.
            add_new_tile()
        # Harmanpal: update "+1" text pop-ups
        text_group.update()
        # Gurmanpal, STEP 8: draw the score and high score at the top.
        #   1. Turn text into a picture:  your_font.render(text, True, WHITE)
        #      The text should say e.g. "Score: 5". Hint: an f-string like f"Score: {score}"
        #   2. Stamp the picture on the window:  win.blit(picture, (x, y))
        #      Try (10, 10) for the score and (180, 10) for the high score.
        #   Do both for score AND high_score (4 lines total).
        score_text = score_font.render(f"Score:{score}", True, WHITE)
        high_score_text = score_font.render(f"High Score:{high_score}", True, WHITE)
        win.blit(score_text,(10,10))
        win.blit(high_score_text,(180,10))

        # column lines
        for i in range(4):
            pygame.draw.line(win, WHITE, (TILE_WIDTH * i, 0), (TILE_WIDTH * i, HEIGHT), 1)

        # Auon: speed = int(get_speed(score) * (FPS / 1000))
        speed = int(get_speed(score) * (FPS / 1000))

        if game_over:
            speed = 0
            if overlay_counter > 20:
                win.blit(red_overlay, (0,0))
            else:
                overlay_counter += 1
            if overlay_counter % 3 == 0:
                win.blit(red_overlay, (0,0))
            # Harmanpal: flashing red overlay
            
            # Darius: 
            draw_game_over()

    # ---------- UPDATE SCREEN ----------
    pygame.draw.rect(win, BLUE, (0, 0, WIDTH, HEIGHT), 2)
    clock.tick(FPS)
    pygame.display.update()

pygame.quit()
