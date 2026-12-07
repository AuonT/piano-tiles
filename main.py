# Waterloo Tiles - CHE 120 group project
# A Piano Tiles game in Python (pygame), played with the D, F, J and K keys instead of the mouse.
# Based on pyGuru's "Piano Tiles Clone with pygame" tutorial:
#   https://github.com/pyGuru123/Python-Games/tree/master/Piano%20Tiles
#
# GROUP MEMBERS
#   Darius Malich (DM::)       GitHub: dmalich6-byte   window and screens
#   Auon Tippu (AT)          GitHub: AuonT           tiles
#   Gurmanpal Banwait (GB)   GitHub: gurmy-b         keys and score
#   Harmanpal Banwait (HB)   GitHub: hbanwait120     sound and effects
#
# CONTROLS: SPACE = start, D F J K = hit a column, R = replay, M = sound on/off, Q / ESC = quit

import json
import random
import pygame
from threading import Thread

from pygame.transform import rotate

pygame.init()

# =============================================================================
# SETTINGS - Darius Malich (DM)
# Window size, tile size, frame rate, colours, and which key hits which column
# =============================================================================
# These set the base game properties for use in the game later DM:
SCREEN = WIDTH, HEIGHT = 600, 700 # DM: This sizes the GUI or Screen that the game will be on (basically the game window) 
TILE_WIDTH = WIDTH // 4 # DM: As the screen is divided into 4 columns, This makes sure every tile has an even width that fits exactly 1 column
TILE_HEIGHT = 130 # DM: This sets how tall the game tiles will be
FPS = 30 # DM: This sets the game's framerate, which will be used later for things like how often the game's values are updated

# DM: These are some base RGB colours that will be used to colour objects in the game 
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (75, 75, 75)
BLUE = (30, 144, 255)
RED = (224, 17, 95)

# DM: This associates each key input to a specific column in the game, 
#     so when a key is pressesed, the code knows to check and update the column associated with that key 
# D F J K keys -> column number (D = far left, K = far right)
KEY_TO_COLUMN = {
    pygame.K_d: 0,
    pygame.K_f: 1,
    pygame.K_j: 2,
    pygame.K_k: 3,
}

# DM: This initializes the game window along with the title of the game and game clock 
win = pygame.display.set_mode(SCREEN)
pygame.display.set_caption("Waterloo Tiles")
clock = pygame.time.Clock() # DM: The game clock is used to keep track of time in the agme and control game framerate 

# =============================================================================
# IMAGES & FONTS - Darius Malich (DM:)
# Background, piano picture, red game-over overlay and the three fonts
# =============================================================================
background = pygame.image.load("Assets/new_bg.png")   # AT: swapped in our own background picture
background = pygame.transform.scale(background, (WIDTH, HEIGHT)) # DM: This scales the background to fit the screen
red_overlay = pygame.image.load("Assets/red overlay.png") # DM: This loads th game over red screen overlay
title = pygame.image.load("Assets/title.png") # DM: This loads the title image 

pygame.font.init()

# DM: these are all the font styles and sizes used for text in the game
title_font = pygame.font.Font("Fonts/Alternity-8w7j.ttf", 60)
text_font = pygame.font.Font("Fonts/Futura condensed.ttf", 30)
text_font2 = pygame.font.Font("Fonts/Marker Felt.ttf", 30)

def outlined_text(font, text, colour=(255, 255, 255), outline=(0, 0, 0), size=2):
    inside = font.render(text, True, colour)
    edge = font.render(text, True, outline)
    surface = pygame.Surface((inside.get_width() + size * 2, inside.get_height() + size * 2), pygame.SRCALPHA)
    for dx in (-size, 0, size):
        for dy in (-size, 0, size):
            surface.blit(edge, (size + dx, size + dy))
    surface.blit(inside, (size, size))
    return surface

# DM: This loads and scales the piano image on the title screen 
piano_img = pygame.image.load('Assets/piano.png')
piano_img = pygame.transform.scale(piano_img, (212, 212))


# =============================================================================
# SOUNDS & EFFECTS - Harmanpal Banwait (HB)
# Buzzer and background music, plus the falling squares, 3-2-1 countdown and "+1" pop-ups
# =============================================================================
buzzer_sound = pygame.mixer.Sound("Sounds/piano-buzzer.mp3")
# AT: the song only plays while you keep hitting tiles: each hit plays the next SLICE_MS of it
SLICE_MS = 1000          # AT: how long the song plays per hit (milliseconds)
music_stop_time = 0     # AT: when the current bit of the song should pause (0 = already paused)
pygame.mixer.music.load("Sounds/song.ogg")
pygame.mixer.music.set_volume(0.5)  #This sets the volume of the background music to a value from 0-1
pygame.mixer.music.play(-1)  #This causes the song to loop from the start when it ends
pygame.mixer.music.pause()   # AT: Wait for the first hit before the song plays
overlay_counter = 0
close_img = pygame.image.load('Assets/closeBtn.png')
replay_img = pygame.image.load('Assets/replay.png')
sound_on_img = pygame.image.load('Assets/soundOnBtn.png')
sound_off_img = pygame.image.load('Assets/soundOffBtn.png')

# Square: a see-through square that falls and spins in the background
class Square(pygame.sprite.Sprite): # HB: creates class called square that is a sprite
    def __init__(self): # HB: this function runs when a new square is created
        super().__init__() # HB: runs pygame set up first so first square can be drawn
        size = random.randint(10,30) # HB: randomly selects size of square from parameters
        self.surface = pygame.Surface((size, size)) # HB: creates blank rectangle which is the size of the square 
        self.surface.fill(random.choice([WHITE, GRAY, BLUE])) # HB: randomly selects the colour of the square from predetermined colours
        self.surface.set_alpha(120) # HB: sets the transparency of the square to 120
        self.rect = self.surface.get_rect(center=(random.randint(0, WIDTH), -size)) # HB:randomly chooses x and y values for the square to be drawn on the screen
        self.fall_speed = random.randint(2, 5) # HB: random speed of squares is selected
        self.angle = 0 # HB: sets angle of the square to be 0 such that it can be rotated later
        self.spin = random.choice([-3, -2, 2, 3]) # HB: chooses counter clockwise or clockwise rotation of the square while setting rotational speed
    def update(self): # HB: this function runs every frame to update the square's position and rotation
        self.rect.y += self.fall_speed # HB: moves square down the screen by the fall speed
        self.angle += self.spin # HB: rotates the square by the spin speed
        if self.rect.top > HEIGHT: # HB: if the square moves off the bottom of the screen, it is removed from the group
            self.kill() # HB: removes said square
            return
        rotated_surface = pygame.transform.rotate(self.surface, self.angle) # HB: rotates the square by angle set earlier
        win.blit(rotated_surface, rotated_surface.get_rect(center=self.rect.center)) # HB: draws the square on the screen at the new rotated angle and position

# Counter: the 3-2-1 countdown shown before the tiles start moving
class Counter:
    def __init__(self): # HB: creates a counter object that is not a sprite, but used to keep track of countdown time
        self.reset() # HB: resets countdown to 3 and last tick to none
    def reset(self):
        self.count = 3
        self.last_tick = None
    def update(self): # HB: this function runs each frame, updating the countdown and drawing it on the screen if > 0
        now = pygame.time.get_ticks() # HB: gets the current time in ms since start of game
        if self.last_tick is None: # HB: if first frame of countdown is reached, last tick is set to now so that countdown can start
            self.last_tick = now # HB: sets last tick to now so that countdown can start
        if self.count > 0 and now - self.last_tick >= 1000: # HB: if countdown > 0 and 1 sec had passed since last tick, countdown is decreased by 1 and last tick is updated to now
            self.count -= 1 # HB: decrease countdown by 1
            self.last_tick = now # HB: updates the last tick to now
        if self.count > 0: # HB: if countdown > 0, it is drawn on screen in the middle
            img = outlined_text(title_font, str(self.count)) # HB: creates image of the countdown number to be drawn
            win.blit(img, img.get_rect(center=(WIDTH//2, HEIGHT//2))) # HB: in the middle of the screen, countdown timer is now present and visible to player
time_counter = Counter() # HB: time_counter is equal to the Counter class

# Text: the "+1" that floats up and fades out when a tile is hit
class Text(pygame.sprite.Sprite): # HB: creates class called text sprites
    def __init__(self, text, center, colour = WHITE): # HB: when a new sprite is create, it is given the text to display, position, and colour
        super(). __init__() # HB: sets up pygame so sprites may be drawn
        self.image = outlined_text(text_font, text, colour) # HB: creates image of text to be drawn on the screen
        self.rect = self.image.get_rect(center=center) # HB: sets position of the text to be drawn on the display
        self.alpha = 255
    def update(self): # HB: this runs each frame, moving the text up and fading it out until it it sremoved from the group
        self.rect.y -= 4 # HB: moves the text up by 4 pixels each frame
        self.alpha -= 12 # HB: decreases the alpha of the text by 12 each frame (fading it out)
        if self.alpha <= 0: # HB: if the text is fully faded out, it is removed
            self.kill() # HB: removes text from the group
            return
        self.image.set_alpha(self.alpha) # HB: sets the alpha of the text to a new value each frame
        win.blit(self.image, self.rect)


# =============================================================================
# GROUPS - Auon Tippu (AT) and Harmanpal Banwait (HB)
# Sprite groups, so every tile / pop-up / square can be moved and drawn with one call
# =============================================================================
tile_group = pygame.sprite.Group()     # AT: the falling piano tiles
text_group = pygame.sprite.Group()     # HB: "+1" pop-ups
square_group = pygame.sprite.Group()   # HB: background squares


# =============================================================================
# SHARED GAME VARIABLES
# Score, tile speed, which screen is showing, and whether the sound is on
# =============================================================================
# DM: This initializes the score, highscore, game speed when the game fisrt starts and sets them to 0 
score = 0
high_score = 0
speed = 0

# DM: This sets up which screen is currently being seen by the user 
# and sets the hoe screen to be visible when the game is first openend
home_page = True
game_page = False
game_over = False
sound_on = True
lives = 3   # DM: you get 3 lives now instead of the game ending on the first mistake


# =============================================================================
# SOUND HELPERS - Harmanpal Banwait (HB)
# Play the buzzer or a piano note, but only when the sound is turned on
# =============================================================================
def play_buzzer(): # HB: Plays buzzer sound when a incorrect key is pressed, only if sound is on
    if not sound_on:
        return
    buzzer_sound.play()
def play_note(notePath): # HB: Plays a piano note when correct key is pressed, if sound is on
    if not sound_on:
        return # HB: if sound is off, it returns and does not play the note
    pygame.mixer.Sound(notePath).play() # HB:plays the note from the path that it is passed, allowing for different notes from json to be played

# =============================================================================
# TILES - Auon Tippu (AT)
# The Tile class, tile speed, adding new tiles with no gaps, and finding the next tile to hit
# =============================================================================
class Tile(pygame.sprite.Sprite): # AT: creates an object called tile that is a sprite and everything below is a function that is part of the tile class
    def __init__(self, x, y, win): # AT: __init__ runs whenever a new tile is created x and y are the coordinates of the tile and win is the window that the tile will be drawn on
        super().__init__() # AT: this runs the pygame setup first so that the tile can be drawn on the window
        self.win = win # AT: saves the window that the tile will be drawn on
        self.color = BLACK # AT: sets the color of the tile to black
        self.alive = True # AT: sets the tile to be alive aka not hit yet

        self.surface = pygame.Surface((TILE_WIDTH, TILE_HEIGHT), pygame.SRCALPHA) # AT: makes a blank rectangle that is the size of the tile
        self.rect = self.surface.get_rect() # AT: rect stores the position of the tile, later moving the tile will self.recy.y
        self.rect.x = x # AT: sets the x position of the tile to the x that was passed in
        self.rect.y = y # AT: sets the y position of the tile to the y that was passed in

    def update(self, speed): # AT: defines the speed of the tile and moves it down the screen
        self.rect.y += speed # AT: it moves the tiles down by speed pixels every frame
        if self.rect.top >= HEIGHT: # AT: checks to see if the tile has moved off the bottom of the screen.
            self.kill() # AT: if its off the screen it kills itself.

        self.surface.fill((0, 0, 0, 0)) # AT: clears the tile canvas before redrawing it
        if self.alive:
            pygame.draw.rect(self.surface, self.color, (0, 0, TILE_WIDTH, TILE_HEIGHT), border_radius=10) # AT: draws the tile on the canvas with rounding the corners
            pygame.draw.rect(self.surface, BLUE, (0, 0, TILE_WIDTH, TILE_HEIGHT), 3, border_radius=8) # AT: draws the blue outline of the tile on the canvas with rounding the corners
        else:
            pygame.draw.rect(self.surface, GRAY, (0, 0, TILE_WIDTH, TILE_HEIGHT), border_radius=8) # AT: a hit tile becomes gray and the blue outline is removed

        self.win.blit(self.surface, self.rect) # AT: blit stamps the tile canvas onto the window at the position of the tile

def get_speed(score): # AT: returns the speed of the tiles based on the score
        return min(200 + 5 * score, 600) # AT: means start at 200 and increase by 5 for every score but max out at 600

def add_new_tile(): # AT: adds a new tile to the game
    if len(tile_group) == 0: # AT: if there are no tiles on the screen, the new tile will be placed just above the screen
        y = -TILE_HEIGHT # AT: if there are no tiles on the screen, the new tile will be placed just above the screen
        last_column = -1 # AT: last column is set to -1 so that the first tile can be placed in any column
    else:
        last = tile_group.sprites()[-1] # AT: gets the last tile that was added to the game
        y = last.rect.top - TILE_HEIGHT # AT: the new tile will be placed just above the last tile
        last_column = last.rect.x // TILE_WIDTH # AT: gets the column of the last tile that was added to the game

    column = random.randint(0, 3) # AT: randomly chooses a column for the new tile to be placed in
    while column == last_column:
        column = random.randint(0, 3)

    tile_group.add(Tile(column * TILE_WIDTH, y, win))
def get_lowest_tile(tile_group): # AT: returns the lowest tile that is still alive
    lowest = None # AT: nothing found yet
    for tile in tile_group: # AT: goes through every tile one at a time.
        if tile.alive: # AT: skips the tiles that we already hit
            if lowest is None or tile.rect.y > lowest.rect.y: # AT: If we haven’t picked one yet, or this tile is lower down than the one we picked
                lowest = tile
    return lowest


# =============================================================================
# KEYS & SCORE - Gurmanpal Banwait (GB)
# Turns a D/F/J/K key press into a hit or a miss, and keeps track of the score and high score
# =============================================================================
score_font = pygame.font.SysFont(None, 32) #GB:score font

def handle_arrow_key(key): #GB: This Function handles the key press inputs and checks if the correct key was pressed
    global score, high_score, game_over, music_stop_time, lives # GB: Handles the key press and updates the score, highscore, game_over variables, and music_stop_time variable to pause the music.
    pressed_column = KEY_TO_COLUMN[key]# GB: gets the column number fo the key pressed
    target_tile = get_lowest_tile(tile_group)# GB: gets the lowest tiles on the page that is still tied
    if target_tile is None: # GB: if there's no tile on the screen the input is ignored
        return
    target_column = target_tile.rect.x//TILE_WIDTH # GB: this gets the column number fo the lowest alive tile 
    if pressed_column == target_column: # GB: if the key pressed matches the column of the lowest alive tile it switches the bool to false and "kills" the tile
        target_tile.alive = False
        score += 1 #GB: once killed the score inreases by 1
        text_group.add(Text("+1", target_tile.rect.center)) #Gb: addsa "+1" pop up effect once clicked
        if score > high_score: #the score overwrite function checks if the new score is higher than the high score and overwites it if it is.
            high_score = score
        # AT: every hit lets the song play a little further
        pygame.mixer.music.unpause()
        music_stop_time = pygame.time.get_ticks() + SLICE_MS
    else: # GB: wrong key takes away a life, the game only ends once ur out of lives
        lives -= 1
        # HB: buzzer for a wrong key
        play_buzzer()
        if lives == 0:
            game_over = True


# =============================================================================
# SONG NOTES - Harmanpal Banwait (HB)
# Loads the songs from notes.json and uses song 1
# =============================================================================


with open('notes.json') as file: # HB: This calls upon/opens the json file containing the lists
    notes_dict = json.load(file) # HB: This creates a dictionary which stores the lists which contain song keys
notes_lists = notes_dict['1'] # HB: This creates a variable which calls upon a certain list from the previous dictionary
notes_counts = 0 # HB: This creates a variable which counts the number of notes in the list
pygame.mixer.set_num_channels(len(notes_lists)) # HB: This sets the number of channels to the length of the list so that all notes can be played at once

# =============================================================================
# SCREENS - Darius Malich (DM)
# Home page, game over screen, and resetting everything for a replay
# =============================================================================

# DM: This function creates the game home page
def draw_home_page():
    # DM: This draws the home screen background
    win.blit(background, (0, 0))

    # DM: This draws the piano icon image on the home screen
    win.blit(piano_img, (WIDTH//2 - piano_img.get_width() // 2, 100))

    # DM: this draws the game title
    title = outlined_text(title_font, "Waterloo Tiles")
    win.blit(title, (WIDTH//2 - title.get_width() // 2, 30))

    # This draws the start instructions
    start_text = outlined_text(text_font, "Press SPACE to start")
    win.blit(start_text, (WIDTH//2 - start_text.get_width() // 2, 400))

# DM: This fucntion draws the game over page
def draw_game_over():

    # DM: This Draws the game over message
    game_over_text = outlined_text(title_font, "Game Over", RED)
    win.blit(game_over_text, (WIDTH//2 - game_over_text.get_width() // 2, 40))

    # DM: This Draws the instructions for if the player wants to play again or quit after they lose
    replay = outlined_text(text_font, "R to replay, Q to quit", RED)
    win.blit(replay, (WIDTH//2 - replay.get_width() // 2, 300))

    
# This function resets the game so it can b played again
def reset_game():

    # DM: The global keyword makes it so the states of these variables are updated for the whole game,
    # instead of just this instance
    global score, speed, game_over, home_page, game_page, music_stop_time, lives

    
    score = 0 # DM: This sets the score to 0 when restarting
    lives = 3   # DM: Give back all 3 lives on replay
    # AT: start the song over from the beginning, paused until the first hit
    pygame.mixer.music.play(-1)
    pygame.mixer.music.pause()
    music_stop_time = 0
    speed = 0 # DM: This sets game speed to 0 when restarting
    game_over = False # DM: This sets the game state to not be game over anymore when restarting

    tile_group.empty()

    # DM: This displays the game page once restarted
    home_page = False
    game_page = True


# =============================================================================
# MAIN GAME LOOP - runs 30 times a second
# Loop structure by Darius Malich (DM); each part is labelled with whose code it is
# =============================================================================
running = True
while running:

    # ---------- EVENTS ----------
    # DM: When the game is quit, the game stops running
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # DM: Escape and q quit the game at any time
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_q):
                running = False

            # DM:: SPACE starts the game when on the home page and sets the game page to be visible 
            if event.key == pygame.K_SPACE:
                running == True
                home_page = False
                game_page = True

            # DM:: R replays the game after game over and resets all game variables to 0
            if event.key == pygame.K_r:
                reset_game()

            # HB: M turns the sound on and off
            if event.key == pygame.K_m: # HB: when m is pressed, it toggles the sound_on variable and sets the volume to zero
                sound_on = not sound_on # HB: reverses the sound_on variable so it can go from true to false and vice versa
                # AT: mute with the volume instead of pausing, so it doesn't mess with the song playing on hits
                if sound_on:
                    pygame.mixer.music.set_volume(0.5)
                else:
                    pygame.mixer.music.set_volume(0)
            # GB: D F J K only count during the game, after the countdown, before game over
            if event.key in KEY_TO_COLUMN and game_page and not game_over and time_counter.count == 0:
                handle_arrow_key(event.key)


    # AT: pause the song when its bit is over, or right away on game over
    if music_stop_time and (pygame.time.get_ticks() > music_stop_time or game_over):
        pygame.mixer.music.pause()
        music_stop_time = 0

    # ---------- DRAW BACKGROUND ----------
    win.blit(background, (0, 0))   # DM:: background image
    # HB: falling background squares
    if random.random() < 0.05: # HB: 5% chance of a new square being added each frame
        square_group.add(Square()) # HB: adds a new square to the square group
    square_group.update() # HB: updates the position of the squares in the group and draws them on the screen


    # ---------- HOME PAGE (DM:) ----------
    # DM: This says that if the home_page state is True, then the code should draw the home page
    if home_page == True:
        draw_home_page()

    # ---------- GAME PAGE ----------
    # DM: This saysthat if the game_page state is True, then the code should draw the game page
    if game_page == True:
        # HB: 3-2-1 countdown (starts again after game over)
        if game_over: # HB: if game over is true, it resets the countdown to 3, so that countdown can be seen again when the game restarts
            time_counter.reset() #HB: resets the countdown to 3
        else:
            time_counter.update() #HB: updates the countdown timer and draws it on the screen if it is greater than 0


        # AT: move the tiles, add new ones, and end the game if an unhit tile reaches the bottom
        if len(tile_group) == 0:
            add_new_tile() # AT: when the game starts and there are no tiles yet this makes the new one.
        for tile in tile_group: # AT: for every tile that there is it moves it down, the tile class is being used here.
            tile.update(speed)
            if tile.alive and tile.rect.bottom >= HEIGHT and not game_over: # AT: if the tile wasn't hit and hits the bottom turns the tile red and ends the game.
                tile.alive = False # AT: marks the missed tile as done so it only takes away 1 life and not one every frame
                lives -= 1 # AT: missing a tile costs a life
                play_buzzer() #HB: This plays the buzzer when a tile gets missed so the player knows they lost a life
                if lives == 0: # AT: if that was the last life the tile turns red and the game ends
                    tile.color = (255, 0, 0)
                    game_over = True
        if tile_group.sprites()[-1].rect.top + speed >= 0: # AT: if the new tile is about to slide onto the screen add a new tile right above.
            add_new_tile()
        # HB: "+1" pop-ups float up and fade
        text_group.update() # HB: updates the position and the alpha of the text in the group and draws them on the screen
        # GB: score and high score at the top of the screen
        score_text = outlined_text(score_font, f"Score:{score}")
        high_score_text = outlined_text(score_font, f"High Score:{high_score}")
        win.blit(score_text,(10,10))
        win.blit(high_score_text,(180,10))
        lives_text = outlined_text(score_font, f"Lives:{lives}") #HB: This shows how many lives the player has left
        win.blit(lives_text,(10,40)) #HB: This puts the lives right under the score

        # lines between the 4 columns
        for i in range(4):
            pygame.draw.line(win, WHITE, (TILE_WIDTH * i, 0), (TILE_WIDTH * i, HEIGHT), 1)

        # AT: tiles speed up as the score goes up (pixels moved per frame)
        speed = int(get_speed(score) * (FPS / 1000))

        # HB: tiles stay still during the countdown
        if time_counter.count > 0: # HB: if the countdown is greater than 0, the speed is put to 0, so tiles dont move during the countdown
            speed = 0

        if game_over:
            speed = 0
            # HB: red flash when the game ends
            if overlay_counter <20: # HB: for the first 20 frames of game over, the red overlay flashes on and off
                overlay_counter += 1 # HB: increases the overlay_counter by 1 so that the overlay flashes 20 times
                if overlay_counter % 3 == 0: # HB: every 3 frames the overlay is drawn to create the flashing effect
                    win.blit(red_overlay, (0, 0))

            # DM:: Draws game over screen
            draw_game_over()

    # ---------- UPDATE SCREEN ----------
    pygame.draw.rect(win, BLUE, (0, 0, WIDTH, HEIGHT), 2)
    clock.tick(FPS)
    pygame.display.update()

pygame.quit()
