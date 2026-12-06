# ORIGINAL CODE, copied unchanged, for the CHE 120 "comment the original code" task.
# Source: "Piano Tiles" by Prajjwal Pathak (pyGuru)
#   Code: https://github.com/pyGuru123/Python-Games/tree/master/Piano%20Tiles
#   Videos: https://www.youtube.com/playlist?list=PLHlrXTRZkTLDIT7mEYUcwzOXHFR47EIpN
#
# Group members (full names and initials):
#   Darius Malich (DM)       GitHub: dmalich6-byte   window and screens
#   Auon Tippu (AT)          GitHub: AuonT           tiles
#   Gurmanpal Banwait (GB)   GitHub: gurmy-b         arrow keys and score
#   Harmanpal Banwait (HB)   GitHub: hbanwait120     sound and effects
#
# Initial every comment you add, e.g.  # AT: this moves the tile down by speed each frame
# =============================================================================

# Piano Tiles

# Author : Prajjwal Pathak (pyguru)
# Date : Thursday, 30 November, 2021

import json
import random
import pygame
from threading import Thread

from objects import Tile, Square, Text, Button, Counter

pygame.init()
SCREEN = WIDTH, HEIGHT = 288, 512
# AT: Each of the 4 columns is a quarter of the window (288 / 4 = 72 px),
#     so one tile fills exactly one column.
TILE_WIDTH = WIDTH // 4
# AT: How tall each tile is. 130 px means about 4 tiles fit on the 512 px screen.
TILE_HEIGHT = 130

# DM: This checks the device's screen resolution that the game is running on
info = pygame.display.Info()
width = info.current_w
height = info.current_h

# DM: This checks to see if the user is playing the game on a mobile device or computer based on the screen width
if width >= height:
	win = pygame.display.set_mode(SCREEN, pygame.NOFRAME)
else:
	win = pygame.display.set_mode(SCREEN, pygame.NOFRAME | pygame.SCALED | pygame.FULLSCREEN)

# DM: This sets the game's framerate
clock = pygame.time.Clock()
FPS = 30

# COLORS *********************************************************************

# DM: This initializes the RGB colours to be used for assets in the game
WHITE = (255, 255, 255)
GRAY = (75, 75, 75)
BLUE = (30, 144, 255)

# IMAGES *********************************************************************

# DM: This initializes the assets that will be used in the game such as 
# 	  the background, title, start and stop button, and the game over red screen
bg_img = pygame.image.load('Assets/bg.png')
bg_img = pygame.transform.scale(bg_img, (WIDTH, HEIGHT))

piano_img = pygame.image.load('Assets/piano.png')
piano_img = pygame.transform.scale(piano_img, (212, 212))

title_img = pygame.image.load('Assets/title.png')
title_img = pygame.transform.scale(title_img, (200, 50))

start_img = pygame.image.load('Assets/start.png')
start_img = pygame.transform.scale(start_img, (120, 40))
start_rect = start_img.get_rect(center=(WIDTH//2, HEIGHT-80))

overlay = pygame.image.load('Assets/red overlay.png')
overlay = pygame.transform.scale(overlay, (WIDTH, HEIGHT))

# MUSIC **********************************************************************

buzzer_fx = pygame.mixer.Sound('Sounds/piano-buzzer.mp3') # HB: the bizzer sound that play when error is made

pygame.mixer.music.load('Sounds/piano-bgmusic.mp3') # HB: the bg music that plays in the game
pygame.mixer.music.set_volume(0.8) # HB: sets volume of the bg music to 80% of max
pygame.mixer.music.play(loops=-1) # HB: plays the bg in a loop until game is exited or paused

# FONTS **********************************************************************
# GB: the score_font is used to display the current score and high score on the game page
score_font = pygame.font.Font('Fonts/Futura condensed.ttf', 32)
title_font = pygame.font.Font('Fonts/Alternity-8w7J.ttf', 30)
gameover_font = pygame.font.Font('Fonts/Alternity-8w7J.ttf', 40)

title_img = title_font.render('Piano Tiles', True, WHITE)

# BUTTONS ********************************************************************
# HB: loads the images for the buttons
close_img = pygame.image.load('Assets/closeBtn.png')
replay_img = pygame.image.load('Assets/replay.png')
sound_off_img = pygame.image.load("Assets/soundOffBtn.png")
sound_on_img = pygame.image.load("Assets/soundOnBtn.png")
# HB: creates the button objects with the images, size, and position
close_btn = Button(close_img, (24, 24), WIDTH // 4 - 18, HEIGHT//2 + 120)
replay_btn = Button(replay_img, (36,36), WIDTH // 2  - 18, HEIGHT//2 + 115)
sound_btn = Button(sound_on_img, (24, 24), WIDTH - WIDTH // 4 - 18, HEIGHT//2 + 120)

# GROUPS & OBJECTS ***********************************************************

# AT: A sprite Group holds every tile on screen, so one loop can move and draw
#     them all, and tile.kill() removes a tile from the group automatically.
tile_group = pygame.sprite.Group()
square_group = pygame.sprite.Group()
text_group = pygame.sprite.Group()

time_counter = Counter(win, gameover_font)

# FUNCTIONS ******************************************************************

# AT: Tile speed grows with the score (200 at the start, +5 per point) so the
#     game gets harder the longer you last. It's turned into pixels per frame below.
def get_speed(score):
	return 200 + 5 * score

def play_notes(notePath): # HB: plays the note from the path that it is passed along, allowing for different notes from json to be played
	pygame.mixer.Sound(notePath).play()

# NOTES **********************************************************************
# HB: loads notes form the json file into a dictionary so that they can be played in order when correct tiles are clicked
with open('notes.json') as file:
	notes_dict = json.load(file)

# VARIABLES ******************************************************************
# GB: Score and high score are used to keep track of the current score and best played scores as int values.
high_score = 0
speed = 0
# GB: clicked is used to check if the mouse has clicked on a tile and pos is used to get the pos of each mouse click on the screen
clicked = False
pos = None

# DM: when the game is first opened it sets the home page to be visible and the game sound on 
home_page = True
game_page = False
game_over = False
sound_on = True

count = 0
overlay_index = 0

# DM: sets the game state to running when it is first opened
running = True
while running:
	# GB: While the game loop is running, pos is set to none so that the postion of the mouse is reset once the loop ends
	pos = None

	count += 1
	if count % 100 == 0:
			square = Square(win) 
			square_group.add(square)
			counter = 0

	# DM: This draws the background imagewith the columns that is visible on every screen in the game
	win.blit(bg_img, (0,0))
	square_group.update()

	# DM: If the game is quit, the game stops running
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			running = False

		# DM: If esacpe or q is pressed, the game quits and exits
		if event.type == pygame.KEYDOWN:
			if event.key == pygame.K_ESCAPE or \
				event.key == pygame.K_q:
				running = False
		# GB: if the game is not over and mouse is clicked the mouse position is stored in the pos variable 
		if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
			pos = event.pos

	if home_page:
		# DM: if the game state is homepage, draw the home page
		win.blit(piano_img, (WIDTH//8, HEIGHT//8))
		win.blit(start_img, start_rect)
		win.blit(title_img, (WIDTH // 2 - title_img.get_width() / 2 + 10, 300))
		# GB: This if statement checks if the mouse postion is equal to the start button position
		if pos and start_rect.collidepoint(pos):
			# GB: Once start is clicked homepage is set to false and the game page loads and the first tile is loaded
			home_page = False
			game_page = True

			# AT: When Start is clicked, make the first tile in a random column (0-3).
			#     It starts one tile-height above the screen (y = -TILE_HEIGHT) so it slides
			#     in from the top instead of suddenly appearing.
			x = random.randint(0, 3)
			t = Tile(x * TILE_WIDTH, -TILE_HEIGHT, win)
			tile_group.add(t)
			# GB: Once the game page loads, the pos is reset to none so that the tile is not hit by the same mouse click that hit start
			pos = None

			notes_list = notes_dict['2'] # HB: gets the list of notes from the notes dictionary using the index 2 (first set of notes) to start the game with 
			note_count = 0 # HB: sets the note count to 0 so that the first note in the list is played first
			pygame.mixer.set_num_channels(len(notes_list)) # HB: sets the number of the channels for the mixer to the lengths of the notes list so all notes can be played without lag

	if game_page:
		time_counter.update()
		if time_counter.count <= 0:
			# AT: Every frame (once the 3-2-1 countdown is over), move each tile down by
			#     `speed` pixels and redraw it. Tile.update is in objects.py.
			for tile in tile_group:
				tile.update(speed)
				# GB: This if statement checks if the mouse postion/input is equal to the postion of the tile
				if pos:
					if tile.rect.collidepoint(pos):
						# GB: If the above statement is true that means the click successfully hit the tile and it's alive value is switched to false (aka hit)
						if tile.alive:
							tile.alive = False
							# GB: Then the score is increased by 1 and if the score is greater than high score, the high scoe value is overwritten by the new score value
							score += 1
							if score >= high_score:
								high_score = score
							
							
							note = notes_list[note_count].strip() # HB: gets notes from the notes list and removes whitespaces 
							th = Thread(target=play_notes, args=(f'Sounds/{note}.ogg', )) # HB: creates a thread to play the note so that it does not block the main game loop, resulting in lag
							th.start() # HB: starts the thread to play the note
							th.join() # HB: waits for the thread to finish playing the note before continuning the game loop
							note_count = (note_count + 1) % len(notes_list) # HB: increments the note count so that the next note is played on the next tile hit, looing back to the start of the list when end is reached

							tpos = tile.rect.centerx - 10, tile.rect.y 
							text = Text('+1', score_font, tpos, win)
							text_group.add(text)
						# GB: Once the tile hitting sequence is complete the pos variable resets and the loop continues from the top
						# This ensures that one tile is hit per mouse click and the pos is reset to click another tile
						pos = None

				# AT: If a tile that was never hit (still alive) reaches the bottom, the player missed it:
				#     turn it red so they can see which one, play the buzzer, and end the game.
				#     `if not game_over` makes this happen only once instead of every frame.
				if tile.rect.bottom >= HEIGHT and tile.alive:
					if not game_over:
						tile.color = (255, 0, 0)
						buzzer_fx.play()
						game_over = True
			# GB: If the pos variable is not none and the game is not over this means a tile was not hit and game is over.
			# the buzzer sound is played and the game over variable is set to true
			if pos: 
				buzzer_fx.play()
				game_over = True

			# AT: This keeps tiles coming forever with no gaps. t is the newest tile ([-1] = last added).
			#     When its top edge is about to come onto the screen (top + speed >= 0), add a new tile
			#     in a random column directly on top of it. y = -TILE_HEIGHT - (0 - t.rect.top) is the
			#     same as t.rect.top - TILE_HEIGHT, so the new tile touches the old one exactly.
			if len(tile_group) > 0:
				t = tile_group.sprites()[-1]
				if t.rect.top + speed >= 0:
					x = random.randint(0, 3)
					y = -TILE_HEIGHT - (0 - t.rect.top)
					t = Tile(x * TILE_WIDTH, y, win)
					tile_group.add(t)

			text_group.update(speed) 
			img1 = score_font.render(f'Score : {score}', True, WHITE)
			win.blit(img1, (70 - img1.get_width() / 2, 10))
			img2 = score_font.render(f'High : {high_score}', True, WHITE)
			win.blit(img2, (200 - img2.get_width() / 2, 10))
			for i in range(4):
				pygame.draw.line(win, WHITE, (TILE_WIDTH * i, 0), (TILE_WIDTH*i, HEIGHT), 1)

			# AT: Turn get_speed's number into whole pixels per frame: 200 * 30 / 1000 = 6 px every frame
			#     at the start. int() because you can't move part of a pixel.
			speed = int(get_speed(score) * (FPS / 1000))

			if game_over:
				# AT: Freeze every tile in place once the game is over.
				speed = 0

				if overlay_index > 20: # HB: after 20 frames of the game over, the overlay is drawn to the screen and the game over screen is displayed
					win.blit(overlay, (0,0)) # HB: draws the overlay to the screen
				
					img1 = gameover_font.render('Game over', True, WHITE)
					img2 = score_font.render(f'Score : {score}', True, WHITE)
					win.blit(img1, (WIDTH // 2 - img1.get_width() / 2, 180))
					win.blit(img2, (WIDTH // 2 - img2.get_width() / 2, 250))

					if close_btn.draw(win): # HB: if the close button is clicked, the game is excited
						running = False # HB: sets the running variable to false which exits the game loop and closes the game

					if replay_btn.draw(win): # HB: if the replay button is clicked, the game is reset and a new round starts
						index = random.randint(1, len(notes_dict)) # HB: gets a random index from the notes dictionary to select a new set of notes for the new round
						notes_list = notes_dict[str(index)] # HB: gets the list of notes from the notes dictionary using the random index
						note_count = 0 # HB: resets the note count to 0 so that the first note in the new list is played first
						pygame.mixer.set_num_channels(len(notes_list)) # HB: sets the number of channels for the mixer to the lengths of the new notes list so all notes can be played without lag

						text_group.empty()
						# AT: Replay: delete all the old tiles so the new round starts with an empty screen.
						tile_group.empty()
						score = 0
						speed = 0
						overlay_index = 0
						game_over = False

						time_counter = Counter(win, gameover_font) # HB: resets the countdown timer so that the new round starts with a 3-2-1 countdown

						# AT: Replay: start the new round with one tile in a random column above the screen,
						#     the same way the game first starts.
						x = random.randint(0, 3)
						t = Tile(x * TILE_WIDTH, -TILE_HEIGHT, win)
						tile_group.add(t)

					if sound_btn.draw(win): # HB: if the sound button is clicked, the sound_on variable is toggled and the button image is updated to reflect the new state
						sound_on = not sound_on # HB: reverses the sound_on variable so it goes from true to false and vice versa
				
						if sound_on: # HB: if the sound is turned on, the button image is updated to the sound on image and the bg music is played
							sound_btn.update_image(sound_on_img) # HB: updates the button image to the sound on image
							pygame.mixer.music.play(loops=-1) # HB: plays the bg music in a loop until game is exited or paused
						else:
							sound_btn.update_image(sound_off_img) # HB: updates the button image to the sound off image
							pygame.mixer.music.stop() # HB: stops the bg music from playing
				else:
					overlay_index += 1 # HB: increases the overlay_index by 1 so that the overlay is drawn after 20 frames of game over
					if overlay_index % 3 == 0: # HB: every 3 frames the overlay is drawn to create the flashing effect
						win.blit(overlay, (0,0))

	pygame.draw.rect(win, BLUE, (0,0, WIDTH, HEIGHT), 2)
	clock.tick(FPS)
	pygame.display.update()

pygame.quit()
