#Uses Pygame Community Edition - install pygame-ce instead of pygame
import pygame
import math
from pathlib import Path

pygame.init()
game_state = "START"
score1 = 0
score2 = 0
net_score = 0
match_length = 5
match_time = match_length

screen = pygame.display.set_mode((800, 600))
font = pygame.font.SysFont("Mono", 36)
clock = pygame.time.Clock()

player1 = pygame.FRect(50, 100, 10, 125)
player2 = pygame.FRect(screen.get_width() - 60, 100, 10, 125)
player_speed = 400
ball = pygame.FRect(400, 300, 10, 10)
ball_vel = pygame.Vector2(-300, 300)
ball_max_speed = 700
max_bounce_y = 300
serve_timer = 0


running = True

def update_game_state (newState) :
    #Handle changing of game state i.e. Start Menu -> Active -> Pause Menu
    global game_state
    game_state = newState

def get_input(dt) :
    keys = pygame.key.get_pressed()
    if keys[pygame.K_w] :
        move_player(player1, -1, dt)
    elif keys[pygame.K_s] :
        move_player(player1, 1, dt)
    
    if keys[pygame.K_UP] :
        move_player(player2, -1, dt)
    elif keys[pygame.K_DOWN] :
        move_player(player2, 1, dt)

def move_player(player, direction, dt) :
    player.y += direction * player_speed * dt
    player.clamp_ip(screen.get_rect())


def move_ball(dt) :
    global serve_timer
    if serve_timer > 0:
        serve_timer -= dt
        if serve_timer <= 0:
            if score1 >= score2:
                ball_vel.update(-300, 300)
            else:
                ball_vel.update(300, 300)
        return

    ball.x += ball_vel.x * dt
    ball.y += ball_vel.y * dt

    if ball.x <= 0 or ball.x >= screen.get_width() - ball.width:
        if ball.x <= 0:
            score_point(2)
        else:
            score_point(1)

def check_collisions():
    if ball.top <= 0:
        ball.top = 0
        ball_vel.y = abs(ball_vel.y)
    elif ball.bottom >= screen.get_height():
        ball.bottom = screen.get_height()
        ball_vel.y = -abs(ball_vel.y)

    if ball.colliderect(player1):
        ball.left = player1.right      # place ball just outside the paddle
        collide_with_player(player1, 1)


    if ball.colliderect(player2):
        ball.right = player2.left
        collide_with_player(player2, -1)

    if ball_vel.length() > ball_max_speed:
        ball_vel.scale_to_length(ball_max_speed)

def collide_with_player(player, x_direction):
    hit = (ball.centery - player.centery) / (player.height / 2)   # -1 (top) to 1 (bottom)
    ball_vel.x = x_direction * abs(ball_vel.x) * 1.1
    ball_vel.y = hit * max_bounce_y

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
    global serve_timer
    ball.center = screen.get_rect().center
    ball_vel.update(0, 0)
    serve_timer = 1.0


def render_text(text, x, y) :
    text_surface = font.render(text, True, (255, 255, 255))
    text_rect = text_surface.get_rect(center=(x, y))
    screen.blit(text_surface, text_rect)

def render_object(color, object) :
    pygame.draw.rect(screen, color, object)

def quit_game() :
    pygame.quit()
    quit()

def end_game():
    global game_state
    game_state = "END"


def read_high_scores():
    # Read high score text file - find the lowest score of the 5 saved scores
    # 
    try:
        with open("high_scores.txt", "r") as file:
            scores = [int(line.strip()) for line in file.readlines()]
    except FileNotFoundError:
        scores = []

    if len(scores) < 5:
        return 0
    return min(scores)
    # Return the lowest high score required to update the list

def display_high_scores():
    try:
        with open("high_scores.txt", "r") as file:
            scores = [int(line.strip()) for line in file.readlines()]
    except FileNotFoundError:
        scores = []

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
        initials = input("Enter your initials (3 letters): ").upper()[:3]
        with open("high_scores.txt", "a") as file:
            file.write(f"{net_score} {initials}\n")
        #if yes
        # Three letter initial entry
        # Save to file
    # If no new high score, do nothing

def restart_game():
    global score1, score2, match_time, match_length
    score1 = 0
    score2 = 0
    match_time = match_length
    player1.center = (50, screen.get_height() / 2)
    player2.center = (screen.get_width() - 60, screen.get_height() / 2)
    spawn_ball()

    update_game_state("PLAY")

while running:
    dt = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            quit_game()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                #Toggle game state between PAUSE and PLAY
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

    screen.fill((30, 30, 30))

    render_object(pygame.Color(255, 255, 255, 255), player1)
    render_object(pygame.Color(255, 255, 255, 255), player2)
    render_object(pygame.Color(255, 255, 255, 255), ball)

    if game_state == "START" :
        render_text("Press SPACEBAR to start", screen.get_rect().centerx, 300)
    elif game_state == "PLAY" :
        match_time -= dt
        if match_time <= 0:
            # End the game
            end_game()
        move_ball(dt)
        get_input(dt)
        check_collisions()
    elif game_state == "PAUSE" :
        render_text("PAUSED", screen.get_rect().centerx, 100)
        render_text("Press ESC to resume", screen.get_rect().centerx, 400)
    elif game_state == "END" :
        net_score = score1 - score2
        render_text("GAME OVER", screen.get_rect().centerx, 100)
        render_text(f"Score: {net_score}", screen.get_rect().centerx, 150)
        render_text("Press SPACEBAR to play again", screen.get_rect().centerx, 400)
        render_text("Press H to view high scores", screen.get_rect().centerx, 450)
    elif game_state == "VIEW-HIGH-SCORES" :
        render_text("Press ESC to return to the main menu", screen.get_rect().centerx, 500)
        display_high_scores()
    
    if game_state != "START" :
        render_text(f"{score1}", 100, 50)
        render_text(f"{score2}", screen.get_width() - 100, 50)
        render_text(f"{math.ceil(match_time)}", screen.get_rect().centerx, 50)
    pygame.display.flip()
