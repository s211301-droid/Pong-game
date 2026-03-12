import pygame
import os
import sys
import random

# Initialize Pygame
pygame.init()
pygame.mixer.init()  # Safe for sounds
# Get the directory where the script (main.py) is located
script_dir = os.path.dirname(os.path.abspath(__file__))
# Change the working directory to that folder
os.chdir(script_dir)

# Constants
WIDTH = 800
HEIGHT = 600
FPS = 60
PADDLE_SPEED = 5
AI_SPEED = 4
BALL_SPEED_X = 10
WIN_SCORE = 5

# Screen setup
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pong - Game Development Course")
clock = pygame.time.Clock()

# Fonts
font_large = pygame.font.Font(None, 74)
font_small = pygame.font.Font(None, 36)

# Sounds (optional - download bounce.wav, score.wav, bg_music.mp3)
bounce_sound = None
score_sound = None
bg_music_playing = False
try:
    # Please put the audio files to the same folder as this file.
    bounce_sound = pygame.mixer.Sound('bounce.mp3')
    score_sound = pygame.mixer.Sound('score.mp3')
    pygame.mixer.music.load('bg_music.mp3')
    pygame.mixer.music.play(-1)
    bg_music_playing = True
except:
    print("Sound files not found - game still works without audio!")
    print("Download free: Pixabay 'pong bounce' for WAVs, freesound.org for chiptune MP3")

# Sprite Classes
class Paddle(pygame.sprite.Sprite):
    def __init__(self, x, y, width=10, height=100):
        super().__init__()
        self.image = pygame.Surface((width, height))
        self.image.fill((255, 255, 255))
        self.rect = self.image.get_rect(topleft=(x, y))
    
    def clamp_position(self):
        self.rect.y = max(0, min(HEIGHT - self.rect.height, self.rect.y))

class Ball(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((15, 15))
        self.image.fill((255, 255, 255))
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        self.reset_velocity()
    
    def reset_velocity(self):
        self.vx = BALL_SPEED_X * random.choice([-1, 1])
        self.vy = random.randint(-4, 4)
    
    def reset(self):
        self.rect.center = (WIDTH // 2, HEIGHT // 2)
        self.reset_velocity()
    
    def update(self, paddle_group, bounce_sound=None, player_scored=None, ai_scored=None):
        # Movement
        self.rect.x += self.vx
        self.rect.y += self.vy
        
        # Wall collisions (top/bottom)
        if self.rect.top <= 0 or self.rect.bottom >= HEIGHT:
            self.vy *= -1
            if bounce_sound:
                bounce_sound.play()
        
        # Paddle collisions
        hit_paddles = pygame.sprite.spritecollide(self, paddle_group, False)
        if hit_paddles:
            self.vx *= -1
            # Angle based on where paddle was hit
            paddle = hit_paddles[0]
            relative_y = (self.rect.centery - paddle.rect.centery) / (paddle.rect.height / 2.0)
            self.vy += relative_y * 3  # Adjust bounce angle
            if bounce_sound:
                bounce_sound.play()
        
        # Scoring (side walls)
        if self.rect.left <= 0:
            if ai_scored:
                ai_scored()
            self.reset()
        elif self.rect.right >= WIDTH:
            if player_scored:
                player_scored()
            self.reset()

# Create sprites and groups
all_sprites = pygame.sprite.Group()
paddles = pygame.sprite.Group()

player_paddle = Paddle(20, HEIGHT // 2 - 50)
ai_paddle = Paddle(WIDTH - 30, HEIGHT // 2 - 50)
ball = Ball()

all_sprites.add(player_paddle, ai_paddle, ball)
paddles.add(player_paddle, ai_paddle)

# Game variables
player_score = 0
ai_score = 0
state = "MENU"  # MENU, PLAYING, GAME_OVER

def reset_game():
    global player_score, ai_score
    player_score = 0
    ai_score = 0
    player_paddle.rect.centery = HEIGHT // 2
    ai_paddle.rect.centery = HEIGHT // 2
    ball.reset()

def player_scored():
    global player_score
    player_score += 1
    if score_sound:
        score_sound.play()

def ai_scored():
    global ai_score
    ai_score += 1
    if score_sound:
        score_sound.play()

# Main game loop
running = True
while running:
    # Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if state == "MENU" and event.key == pygame.K_SPACE:
                state = "PLAYING"
            elif state == "GAME_OVER" and event.key == pygame.K_SPACE:
                state = "MENU"
                reset_game()
    
    # Update logic (only in PLAYING state)
    if state == "PLAYING":
        # Player movement (W/S or UP/DOWN)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            player_paddle.rect.y -= PADDLE_SPEED
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            player_paddle.rect.y += PADDLE_SPEED
        
        # AI movement (follow ball y-position)
        if ball.rect.centery < ai_paddle.rect.centery:
            ai_paddle.rect.y -= AI_SPEED
        elif ball.rect.centery > ai_paddle.rect.centery:
            ai_paddle.rect.y += AI_SPEED
        
        # Clamp paddles to screen
        player_paddle.clamp_position()
        ai_paddle.clamp_position()
        
        # Update ball
        ball.update(paddles, bounce_sound, player_scored, ai_scored)
        
        # Check win condition
        if player_score >= WIN_SCORE or ai_score >= WIN_SCORE:
            state = "GAME_OVER"
    
    # Draw everything
    screen.fill((10, 10, 30))  # Dark space background
    
    # Midline dashes
    for i in range(0, HEIGHT, 40):
        pygame.draw.rect(screen, (200, 200, 200), (WIDTH // 2 - 2, i, 4, 20))
    
    # Draw sprites
    all_sprites.draw(screen)
    
    # State-specific UI
    if state == "MENU":
        title = font_large.render("PONG", True, (255, 255, 255))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 100))
        
        start_text = font_small.render("Press SPACE to Start", True, (200, 200, 200))
        screen.blit(start_text, (WIDTH // 2 - start_text.get_width() // 2, HEIGHT // 2))
        
        controls = font_small.render("Controls: W/S or UP/DOWN", True, (150, 150, 150))
        screen.blit(controls, (WIDTH // 2 - controls.get_width() // 2, HEIGHT // 2 + 50))
    
    elif state == "PLAYING":
        # Score display
        score_text = font_large.render(f"{player_score}    {ai_score}", True, (255, 255, 255))
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 20))
    
    elif state == "GAME_OVER":
        # Winner text
        if player_score >= WIN_SCORE:
            winner_text = font_large.render("YOU WIN!", True, (0, 255, 0))
        else:
            winner_text = font_large.render("AI WINS!", True, (255, 0, 0))
        screen.blit(winner_text, (WIDTH // 2 - winner_text.get_width() // 2, HEIGHT // 2 - 50))
        
        restart_text = font_small.render("Press SPACE to Play Again", True, (255, 255, 255))
        screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 20))
        
        # Final score
        final_score = font_small.render(f"Final Score: {player_score} - {ai_score}", True, (200, 200, 200))
        screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, HEIGHT // 2 + 70))
    
    # Update display
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()