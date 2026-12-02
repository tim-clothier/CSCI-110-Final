#Manages game state, hosts functions
import pygame

pygame.init()
game_state = "START"

player1 = pygame.Rect(200, 100, 50, 10)
player2 = pygame.draw.rect
player_speed = 0.001

pygame.display.init()
screen = pygame.display.set_mode((600, 600))
font = pygame.font.SysFont("Mono", 36)
clock = pygame.time.Clock()
running = True

def UpdateGameState (newState) :
    #Handle changing of game state i.e. Start Menu -> Active -> Pause Menu
    global game_state
    oldState = game_state

    if oldState == "START" :
        game_state = "PLAY"
        #Initialize game
    if oldState == "PLAY" :
        game_state = "PAUSE"
        #Freeze game updates and display pause screen
    if oldState == "PAUSE" :
        game_state = "PLAY"
            #Return game to PLAY state from PAUSE screen
    return

def GetInput() :
    keys = pygame.key.get_pressed()
    if keys[pygame.K_w] :
        MovePlayer(0, player_speed * -1)
    elif keys[pygame.K_s] :
        MovePlayer(0, player_speed)
    return

def MovePlayer(delta_x, delta_y) :
    player1.move_ip(player1.x + delta_x, player1.y + delta_y)

def RenderText(text, x, y) :
    text_surface = font.render(text, True, (255, 255, 255))
    text_rect = text_surface.get_rect(center=(x, y))
    screen.blit(text_surface, text_rect)
    print("Rendering text...")

def RenderPlayer(color, player) :
    pygame.draw.rect(screen, color, player, player.width)

def QuitGame() :
    pygame.quit()
    quit()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            QuitGame()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                #Toggle game state between PAUSE and PLAY
                if game_state == "PLAY" :
                    UpdateGameState("PAUSE")
                elif game_state == "PAUSE" :
                    UpdateGameState("PLAY")
                elif game_state == "START" :
                    QuitGame()
            if event.key == pygame.K_SPACE:
                if game_state == "START" :
                    UpdateGameState("PLAY")

    GetInput()

    screen.fill((30, 30, 30))

    RenderPlayer(pygame.Color(255, 255, 255, 255), player1)

    if game_state == "START" :
        RenderText("Press SPACEBAR to start", 300, 300)
    elif game_state == "PAUSE" :
        RenderText("PAUSED", 300, 100)
        RenderText("Press ESC to resume", 300, 400)

    pygame.display.flip()
    clock.tick(60)
    print(game_state)

