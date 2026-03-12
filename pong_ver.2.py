import pygame
import sys
import random
import math

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
RED = (255, 50, 50)
GREEN = (50, 255, 50)

# Paddle settings
PADDLE_WIDTH = 15
PADDLE_HEIGHT = 100
PADDLE_SPEED = 7

# Ball settings
BALL_SIZE = 15
BALL_SPEED_X = 10
BALL_SPEED_Y = 10

class Paddle:
    def __init__(self, x, y, is_player=False):
        self.rect = pygame.Rect(x, y, PADDLE_WIDTH, PADDLE_HEIGHT)
        self.speed = PADDLE_SPEED
        self.is_player = is_player
        self.ai_error = 0  # For AI difficulty
        
    def move_up(self):
        if self.rect.top > 0:
            self.rect.y -= self.speed
            
    def move_down(self):
        if self.rect.bottom < WINDOW_HEIGHT:
            self.rect.y += self.speed
            
    def ai_move(self, ball, difficulty):
        """AI movement with adjustable difficulty"""
        if difficulty == "easy":
            # Easy AI - moves slower and has random errors
            self.speed = PADDLE_SPEED * 0.4
            self.ai_error = random.randint(-30, 30)
        elif difficulty == "medium":
            # Medium AI - normal speed with small errors
            self.speed = PADDLE_SPEED * 0.7
            self.ai_error = random.randint(-15, 15)
        else:  # hard
            # Hard AI - fast and accurate
            self.speed = PADDLE_SPEED 
            self.ai_error = random.randint(-5, 5)
            
        # Predict where the ball will be
        if ball.speed_x > 0:  # Ball moving towards AI
            target_y = ball.rect.centery + self.ai_error
            
            # Add some prediction based on ball trajectory
            if ball.speed_y != 0:
                # Simple prediction - adjust based on ball's vertical speed
                target_y += ball.speed_y * 2
                
            # Move towards predicted position
            if self.rect.centery < target_y and self.rect.bottom < WINDOW_HEIGHT:
                self.rect.y += self.speed
            elif self.rect.centery > target_y and self.rect.top > 0:
                self.rect.y -= self.speed
                
    def draw(self, screen):
        color = GREEN if self.is_player else RED
        pygame.draw.rect(screen, color, self.rect)

class Ball:
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.rect = pygame.Rect(WINDOW_WIDTH // 2 - BALL_SIZE // 2, 
                               WINDOW_HEIGHT // 2 - BALL_SIZE // 2, 
                               BALL_SIZE, BALL_SIZE)
        # Random initial direction
        angle = random.uniform(-math.pi/4, math.pi/4)
        direction = random.choice([-1, 1])
        self.speed_x = BALL_SPEED_X * direction * math.cos(angle)
        self.speed_y = BALL_SPEED_Y * math.sin(angle)
        
    def move(self):
        self.rect.x += self.speed_x
        self.rect.y += self.speed_y
        
        # Top and bottom collision
        if self.rect.top <= 0:
            self.rect.top = 0
            self.speed_y *= -1
        elif self.rect.bottom >= WINDOW_HEIGHT:
            self.rect.bottom = WINDOW_HEIGHT
            self.speed_y *= -1
            
    def draw(self, screen):
        pygame.draw.rect(screen, WHITE, self.rect)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Single Player Pong")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        # Create paddles (player on left, AI on right)
        self.player_paddle = Paddle(50, WINDOW_HEIGHT // 2 - PADDLE_HEIGHT // 2, is_player=True)
        self.ai_paddle = Paddle(WINDOW_WIDTH - 50 - PADDLE_WIDTH, 
                              WINDOW_HEIGHT // 2 - PADDLE_HEIGHT // 2, is_player=False)
        
        # Create ball
        self.ball = Ball()
        
        # Scores
        self.player_score = 0
        self.ai_score = 0
        
        # Game states
        self.game_active = True
        self.game_over = False
        self.paused = False
        
        # Difficulty settings
        self.difficulties = ["easy", "medium", "hard"]
        self.current_difficulty = "medium"
        
        # Menu state
        self.in_menu = True
        self.menu_options = ["Start Game", "Difficulty: Medium", "Quit"]
        self.selected_option = 0
        
    def handle_menu_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.selected_option = (self.selected_option - 1) % len(self.menu_options)
                elif event.key == pygame.K_DOWN:
                    self.selected_option = (self.selected_option + 1) % len(self.menu_options)
                elif event.key == pygame.K_RETURN:
                    if self.selected_option == 0:  # Start Game
                        self.in_menu = False
                        self.reset_game()
                    elif self.selected_option == 1:  # Change Difficulty
                        current_index = self.difficulties.index(self.current_difficulty)
                        next_index = (current_index + 1) % len(self.difficulties)
                        self.current_difficulty = self.difficulties[next_index]
                        self.menu_options[1] = f"Difficulty: {self.current_difficulty.capitalize()}"
                    elif self.selected_option == 2:  # Quit
                        return False
                elif event.key == pygame.K_ESCAPE:
                    if not self.in_menu:
                        self.in_menu = True
        return True
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.in_menu = True
                if event.key == pygame.K_p:
                    self.paused = not self.paused
                if event.key == pygame.K_SPACE and self.game_over:
                    self.reset_game()
        return True
        
    def update(self):
        if self.in_menu or self.paused or self.game_over or not self.game_active:
            return
            
        keys = pygame.key.get_pressed()
        
        # Player paddle controls (W/S)
        if keys[pygame.K_w]:
            self.player_paddle.move_up()
        if keys[pygame.K_s]:
            self.player_paddle.move_down()
            
        # AI movement
        self.ai_paddle.ai_move(self.ball, self.current_difficulty)
            
        # Move ball
        self.ball.move()
        
        # Ball collision with paddles
        if self.ball.rect.colliderect(self.player_paddle.rect):
            if self.ball.speed_x < 0:
                # Calculate bounce angle based on where ball hits paddle
                relative_intersect_y = (self.player_paddle.rect.centery - self.ball.rect.centery)
                normalized_intersect = relative_intersect_y / (PADDLE_HEIGHT / 2)
                bounce_angle = normalized_intersect * (math.pi / 3)  # Max 60 degrees
                
                self.ball.speed_x = abs(self.ball.speed_x) * math.cos(bounce_angle)
                self.ball.speed_y = -self.ball.speed_y * math.sin(bounce_angle)
                
                # Ensure minimum speed
                if abs(self.ball.speed_x) < 2:
                    self.ball.speed_x = 2 * (1 if self.ball.speed_x > 0 else -1)
                
        if self.ball.rect.colliderect(self.ai_paddle.rect):
            if self.ball.speed_x > 0:
                # Similar bounce calculation for AI paddle
                relative_intersect_y = (self.ai_paddle.rect.centery - self.ball.rect.centery)
                normalized_intersect = relative_intersect_y / (PADDLE_HEIGHT / 2)
                bounce_angle = normalized_intersect * (math.pi / 3)
                
                self.ball.speed_x = -abs(self.ball.speed_x) * math.cos(bounce_angle)
                self.ball.speed_y = -self.ball.speed_y * math.sin(bounce_angle)
                
        # Score points
        if self.ball.rect.left <= 0:
            self.ai_score += 1
            self.ball.reset()
            
        if self.ball.rect.right >= WINDOW_WIDTH:
            self.player_score += 1
            self.ball.reset()
            
        # Check for game over (score limit)
        if self.player_score >= 5 or self.ai_score >= 5:
            self.game_over = True
            
    def draw_menu(self):
        self.screen.fill(BLACK)
        
        # Draw title
        title_font = pygame.font.Font(None, 72)
        title_text = title_font.render("PONG", True, WHITE)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 150))
        self.screen.blit(title_text, title_rect)
        
        subtitle_text = self.small_font.render("Single Player", True, GRAY)
        subtitle_rect = subtitle_text.get_rect(center=(WINDOW_WIDTH // 2, 200))
        self.screen.blit(subtitle_text, subtitle_rect)
        
        # Draw menu options
        for i, option in enumerate(self.menu_options):
            color = GREEN if i == self.selected_option else WHITE
            text = self.font.render(option, True, color)
            text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, 300 + i * 50))
            self.screen.blit(text, text_rect)
            
        # Draw controls info
        controls = [
            "Controls:",
            "W/S - Move paddle up/down",
            "P - Pause game",
            "ESC - Return to menu"
        ]
        
        y_offset = 500
        for control in controls:
            control_text = self.small_font.render(control, True, GRAY)
            control_rect = control_text.get_rect(center=(WINDOW_WIDTH // 2, y_offset))
            self.screen.blit(control_text, control_rect)
            y_offset += 25
            
        pygame.display.flip()
        
    def draw(self):
        if self.in_menu:
            self.draw_menu()
            return
            
        self.screen.fill(BLACK)
        
        # Draw center line
        for i in range(0, WINDOW_HEIGHT, 30):
            if i % 60 == 0:
                pygame.draw.rect(self.screen, GRAY, (WINDOW_WIDTH // 2 - 2, i, 4, 20))
        
        # Draw paddles
        self.player_paddle.draw(self.screen)
        self.ai_paddle.draw(self.screen)
        
        # Draw ball
        self.ball.draw(self.screen)
        
        # Draw scores
        player_text = self.font.render(str(self.player_score), True, GREEN)
        ai_text = self.font.render(str(self.ai_score), True, RED)
        self.screen.blit(player_text, (WINDOW_WIDTH // 4, 50))
        self.screen.blit(ai_text, (3 * WINDOW_WIDTH // 4, 50))
        
        # Draw difficulty indicator
        diff_text = self.small_font.render(f"Difficulty: {self.current_difficulty.capitalize()}", True, GRAY)
        self.screen.blit(diff_text, (10, 10))
        
        # Draw pause indicator
        if self.paused:
            pause_text = self.font.render("PAUSED", True, WHITE)
            pause_rect = pause_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            self.screen.blit(pause_text, pause_rect)
            
        # Draw game over message
        if self.game_over:
            if self.player_score >= 5:
                result_text = self.font.render("YOU WIN!", True, GREEN)
            else:
                result_text = self.font.render("GAME OVER", True, RED)
                
            restart_text = self.small_font.render("Press SPACE to play again", True, WHITE)
            
            result_rect = result_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 30))
            restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30))
            
            self.screen.blit(result_text, result_rect)
            self.screen.blit(restart_text, restart_rect)
            
        pygame.display.flip()
        
    def reset_game(self):
        self.player_score = 0
        self.ai_score = 0
        self.game_over = False
        self.paused = False
        self.ball.reset()
        
    def run(self):
        running = True
        while running:
            if self.in_menu:
                running = self.handle_menu_events()
            else:
                running = self.handle_events()
                self.update()
            self.draw()
            self.clock.tick(FPS)
            
        pygame.quit()
        sys.exit()

def main():
    game = Game()
    game.run()

if __name__ == "__main__":
    main()