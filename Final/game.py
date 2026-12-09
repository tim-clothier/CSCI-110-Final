#Uses Pygame Community Edition - install pygame-ce instead of pygame
import pygame
import math
from pathlib import Path

# Declare startup values
pygame.init()
game_state = "START"
score1 = 0
score2 = 0
net_score = 0
match_length = 5
match_time = match_length

# Declare display elements
screen = pygame.display.set_mode((800, 600))
font = pygame.font.SysFont("Mono", 36)
clock = pygame.time.Clock()

# Declare game objects
player1 = pygame.FRect(50, 100, 10, 125)
player2 = pygame.FRect(screen.get_width() - 60, 100, 10, 125)
player_speed = 400
ball = pygame.FRect(400, 300, 10, 10)
ball_vel = pygame.Vector2(-300, 300)
ball_max_speed = 700
max_bounce_y = 300
serve_timer = 0

# Main game loop flag
running = True

def update_game_state (newState) :
    #Handle changing of game state i.e. Start Menu -> Active -> Pause Menu
    global game_state
    game_state = newState

def get_input(dt) :
    # Watch for player input - these are *held* buttons, for gameplay controls, not pressed buttons for menus
    keys = pygame.key.get_pressed()

    # Player 1 controls
    if keys[pygame.K_w] :
        move_player(player1, -1, dt)
    elif keys[pygame.K_s] :
        move_player(player1, 1, dt)

    # Player 2 controls
    if keys[pygame.K_UP] :
        move_player(player2, -1, dt)
    elif keys[pygame.K_DOWN] :
        move_player(player2, 1, dt)

def move_player(player, direction, dt) :
    # Move the player paddle up or down based on input direction and delta time
    player.y += direction * player_speed * dt

    # Keep player bounded to the screen
    player.clamp_ip(screen.get_rect())

def move_ball(dt) :
    # Move the ball based on its velocity and delta time

    # Setup and manage serve timer and initial ball velocity after a point is scored i.e. ball went off screen laterally
    global serve_timer
    if serve_timer > 0:
        serve_timer -= dt
        if serve_timer <= 0:
            if score1 <= score2:
                ball_vel.update(-300, 300)
            else:
                ball_vel.update(300, 300)
        return

    # Move the ball based on its current velocity and the elapsed time (dt)
    ball.x += ball_vel.x * dt
    ball.y += ball_vel.y * dt

    # Check if the ball went off the screen laterally and score a point if it did
    if ball.x <= 0 or ball.x >= screen.get_width() - ball.width:
        if ball.x <= 0:
            score_point(2)
        else:
            score_point(1)

def check_collisions():
    # Check for collisions with the top and bottom of the screen - reverse ball's y velocity on collision
    if ball.top <= 0:
        ball.top = 0
        ball_vel.y = abs(ball_vel.y)
    elif ball.bottom >= screen.get_height():
        ball.bottom = screen.get_height()
        ball_vel.y = -abs(ball_vel.y)

    # Check for collisions with the player paddles - call collide_with_player() on collision to manage velocity change
    if ball.colliderect(player1) and ball_vel.x < 0:
        ball.left = player1.right      # place ball just outside the paddle
        collide_with_player(player1, 1)

    if ball.colliderect(player2) and ball_vel.x > 0:
        ball.right = player2.left
        collide_with_player(player2, -1)

def collide_with_player(player, x_direction):
    # Calculate collision point based on center of player object vs ball object
    hit = (ball.centery - player.centery) / (player.height / 2)   # -1 (top) to 1 (bottom)

    # Increase ball velocity after each hit
    ball_vel.x = x_direction * abs(ball_vel.x) * 1.1

    # Change ball's y velocity based on collision point
    ball_vel.y = hit * max_bounce_y

    # Limit the ball's speed to the maximum allowed speed
    if ball_vel.length() > ball_max_speed:
        ball_vel.scale_to_length(ball_max_speed)

def score_point(player):
    global score1, score2

    if player == 1:
        # Handle scoring for player1
        score1 += 1
    elif player == 2:
        # Handle scoring for player2
        score2 += 1

    #Display ball, with 1 second delay before moving it
    spawn_ball()

def spawn_ball():
    # Center the ball on the screen and reset its velocity, then start the serve timer
    global serve_timer
    ball.center = screen.get_rect().center
    ball_vel.update(0, 0)
    serve_timer = 1.0

def render_text(text, x, y) :
    # Render text on the screen at the specified coordinates - general use
    text_surface = font.render(text, True, (255, 255, 255))
    text_rect = text_surface.get_rect(center=(x, y))
    screen.blit(text_surface, text_rect)

def render_object(color, object) :
    # Render a rectangular object on the screen with the specified color
    pygame.draw.rect(screen, color, object)

def quit_game() :
    pygame.quit()
    quit()

def end_game():
    global game_state
    game_state = "END"


def read_high_scores():
    # Read high score text file - find the lowest score of the 5 saved scores
    try:
        with open("high_scores.txt", "r") as file:
            scores = [int(line.strip()) for line in file.readlines()]
            # If there are fewer than 5 scores, return 0 as the minimum score to beat
            if len(scores) < 5:
                    return 0
            return min(scores)
    except FileNotFoundError:
        # If the high score file doesn't exist, return 0 as the minimum score to beat
        return 0

def display_high_scores():
    # Read the high_scores.txt file, create a scores list, and display them on the screen
    try:
        with open("high_scores.txt", "r") as file:
            scores = [int(line.strip()) for line in file.readlines()]
    except FileNotFoundError:
        scores = []

    # Display the high scores on the screen, starting from a vertical offset and incrementing for each score
    y_offset = 100
    render_text("High Scores", screen.get_rect().centerx, y_offset)
    y_offset += 40
    for i, score in enumerate(scores):
        render_text(f"{i + 1}. {score}", screen.get_rect().centerx, y_offset)
        y_offset += 30

def update_high_scores():
    # Read high score text file
    min_score = read_high_scores()
    # Determine if new high score
    if net_score > min_score:
        # If the new score is higher than the minimum score, prompt for initials and save it over the lowest score - max 5 scores in the list
        with open("high_scores.txt", "r") as file:
            scores = [line.strip() for line in file.readlines()]
        if len(scores) >= 5:
            # Remove the lowest score
            scores.remove(str(min_score))
        with open("high_scores.txt", "w") as file:
            for score in scores:
                file.write(f"{score}\n")
        initials = input("Enter your initials (3 letters): ").upper()[:3]
        with open("high_scores.txt", "a") as file:
            file.write(f"{net_score} {initials}\n")

def restart_game():
    # Reset the game state to initial values for a new match
    global score1, score2, match_time, match_length
    score1 = 0
    score2 = 0
    match_time = match_length

    # Reset player positions and spawn the ball at the center of the screen
    player1.centery = screen.get_height() / 2
    player2.centery = screen.get_height() / 2


    spawn_ball()

    # Update the game state to PLAY after restarting the game
    update_game_state("PLAY")

while running:
# Calculate delta time
    dt = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            quit_game()
        if event.type == pygame.KEYDOWN:
            # Handle keydown events - these are key *presses*, for menus/navigation
            # Each branch determines how the escape or space key press affects the current game state
            if event.key == pygame.K_ESCAPE:
                if game_state == "PLAY" :
                    update_game_state("PAUSE")
                elif game_state == "PAUSE" :
                    update_game_state("PLAY")
                elif game_state == "START" :
                    quit_game()
                elif game_state == "END" :
                    quit_game()
                elif game_state == "VIEW-HIGH-SCORES" :
                    update_game_state("START")
                elif game_state == "ENTER-INITIALS" :
                    update_game_state("END")
            if event.key == pygame.K_SPACE:
                if game_state == "START" :
                    update_game_state("PLAY")
                elif game_state == "END" :
                    restart_game()

    # Clear the screen with a dark gray background before rendering game objects
    screen.fill((30, 30, 30))

    # Render the player and ball objects on the screen
    render_object(pygame.Color(255, 255, 255, 255), player1)
    render_object(pygame.Color(255, 255, 255, 255), player2)
    render_object(pygame.Color(255, 255, 255, 255), ball)


    # Main game logic and handling - this is where functions are called and rendering is done
    if game_state == "START" :
        # Display the start screen message
        render_text("Press SPACEBAR to start", screen.get_rect().centerx, 300)
    elif game_state == "PLAY" :
        # Active play state - this is where the player has input, the ball is moving, and the match timer is ticking down
        match_time -= dt
        if match_time <= 0:
            # End the game
            end_game()
        move_ball(dt)
        get_input(dt)
        check_collisions()
    elif game_state == "PAUSE" :
        # Paused state - gameplay is frozen, timer doesn't decrement, and resume text is displayed
        render_text("PAUSED", screen.get_rect().centerx, 100)
        render_text("Press ESC to resume", screen.get_rect().centerx, 400)
    elif game_state == "END" :
        # End of game state - display final score and options to restart or view high scores
        net_score = score1 - score2
        render_text("GAME OVER", screen.get_rect().centerx, 100)
        render_text(f"Score: {net_score}", screen.get_rect().centerx, 150)
        render_text("Press SPACEBAR to play again", screen.get_rect().centerx, 400)
        render_text("Press H to view high scores", screen.get_rect().centerx, 450)
    elif game_state == "VIEW-HIGH-SCORES" :
        render_text("Press ESC to return to the main menu", screen.get_rect().centerx, 500)
        display_high_scores()
    
    if game_state != "START" and game_state != "VIEW-HIGH-SCORES" and game_state != "PAUSE" :
        # List game states which should *not* display the score and match timer
        render_text(f"{score1}", 100, 50)
        render_text(f"{score2}", screen.get_width() - 100, 50)
        render_text(f"{math.ceil(match_time)}", screen.get_rect().centerx, 50)

    # Update the display with all rendered objects and text
    pygame.display.flip()