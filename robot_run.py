import pygame
import random
import os
import sys

# --- 1. CONFIGURATION ---

# Screen dimensions (Landscape Mode)
SCREEN_WIDTH = 700
SCREEN_HEIGHT = 500
pygame.init() # Initialize Pygame once at the start of the script
SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Red Robot's Glitch Run")

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
SKY_BLUE = (135, 206, 235)  # Normal background color
POWER_RED = (255, 0, 0)     # Gap Power Run background color
SPEED_BLUE = (0, 0, 255)    # Speed Boost background color
GRAY = (150, 150, 150)
DARK_GRAY = (100, 100, 100)
LIGHT_GRAY = (200, 200, 200)

# Game speed/difficulty
FPS = 60 # Default is High Quality
PIPE_SPEED_NORMAL = 3 
PIPE_SPEED_BOOST = 15 
current_pipe_speed = PIPE_SPEED_NORMAL

# --- Helper Functions for Menus ---
def draw_text(surface, text, size, color, x, y):
    font = pygame.font.Font(None, size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect(center=(x, y))
    surface.blit(text_surface, text_rect)
    return text_rect

def create_button(surface, rect, text, text_size, base_color, hover_color, text_color, mouse_pos):
    hover = rect.collidepoint(mouse_pos)
    color = hover_color if hover else base_color
    pygame.draw.rect(surface, color, rect, border_radius=10)
    text_rect = draw_text(surface, text, text_size, text_color, rect.centerx, rect.centery)
    return hover

def draw_gear_icon(surface, color, center_x, center_y, size=30):
    # This is a simple representation of a gear icon
    radius = size
    
    # Main Circle
    pygame.draw.circle(surface, color, (center_x, center_y), radius, 2)
    
    # Inner Circle
    pygame.draw.circle(surface, color, (center_x, center_y), radius // 3)
    
    # Spokes (simple cross pattern)
    pygame.draw.line(surface, color, (center_x - radius, center_y), (center_x + radius, center_y), 2)
    pygame.draw.line(surface, color, (center_x, center_y - radius), (center_x, center_y + radius), 2)
# --- End Helper Functions ---


# --- 2. GAME OBJECT CLASSES ---
class RedRobot(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        
        sprite_size = (60, 60) 
        
        try:
            # Using placeholder logic for the environment where assets are not present
            original_normal = pygame.image.load(os.path.join('assets', 'robot_sprite.png')).convert_alpha()
            self.original_normal_image = pygame.transform.smoothscale(original_normal, sprite_size)
            original_power = pygame.image.load(os.path.join('assets', 'power_robot_sprite.png')).convert_alpha()
            self.original_power_image = pygame.transform.smoothscale(original_power, sprite_size)
            
        except pygame.error as e:
            fallback = pygame.Surface(sprite_size)
            fallback.fill((255, 0, 0))
            self.original_normal_image = fallback
            fallback_power = pygame.Surface(sprite_size)
            fallback_power.fill((255, 0, 255))
            self.original_power_image = fallback_power
        
        self.is_power_active = False 
        self.current_original_image = self.original_normal_image 
        self.image = self.current_original_image.copy() 

        self.rect = self.image.get_rect()
        collision_shrink = 20
        self.rect.inflate_ip(-collision_shrink, -collision_shrink) 
        
        self.rect.center = (70, SCREEN_HEIGHT // 2) 
        self.velocity = 0
        self.gravity = 0.5
        self.flap_strength = -8
        self.max_down_angle = 90
        
        self.draw_rect = self.image.get_rect(center=self.rect.center) 

    def set_power_state(self, is_active):
        if self.is_power_active != is_active:
            self.is_power_active = is_active
            
            if is_active:
                self.current_original_image = self.original_power_image
            else:
                self.current_original_image = self.original_normal_image

    def update(self, game_started=True):
        if game_started:
            self.velocity += self.gravity
            self.rect.y += self.velocity

            target_angle = self.velocity * 5
            target_angle = max(-20, min(self.max_down_angle, target_angle))

            self.image = pygame.transform.rotate(self.current_original_image, -target_angle)
            
            self.draw_rect = self.image.get_rect(center=self.rect.center) 

            robot_crashed = False
            if self.rect.bottom >= SCREEN_HEIGHT:
                self.rect.bottom = SCREEN_HEIGHT
                self.velocity = 0
                robot_crashed = True
                
            if self.rect.top <= 0:
                self.rect.top = 0
                self.velocity = 0
                
            return robot_crashed
        return False 

    def flap(self):
        self.velocity = self.flap_strength

class Pipe(pygame.sprite.Sprite):
    def __init__(self, x, y, position):
        super().__init__()
        self.width = 60
        self.height = 500 

        self.image = pygame.Surface([self.width, self.height])
        self.image.fill(BLACK)
        
        pygame.draw.rect(self.image, WHITE, (0, 0, self.width, 20))
        
        if position == 1:
            pygame.draw.rect(self.image, WHITE, (0, self.height - 20, self.width, 20))
            self.rect = self.image.get_rect(midbottom=(x, y))
        else:
            self.rect = self.image.get_rect(midtop=(x, y))
        
        self.scored = False
        
    def update(self):
        self.rect.x -= current_pipe_speed 
        if self.rect.right < 0:
            self.kill()

class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.size = (45, 45) 
        self.speed = PIPE_SPEED_NORMAL

        try:
            if os.path.exists(os.path.join('assets', 'OIP (1).webp')):
                original_image = pygame.image.load(os.path.join('assets', 'OIP (1).webp')).convert_alpha()
            else:
                original_image = pygame.image.load(os.path.join('assets', 'power_robot_sprite.png')).convert_alpha()
                
            self.image = pygame.transform.smoothscale(original_image, self.size)
            
        except pygame.error:
            self.image = pygame.Surface(self.size, pygame.SRCALPHA)
            pygame.draw.circle(self.image, (0, 255, 0), (self.size[0]//2, self.size[1]//2), self.size[0]//2)

        self.rect = self.image.get_rect(center=(x, y))

    def update(self):
        self.rect.x -= current_pipe_speed
        if self.rect.right < 0:
            self.kill()

class SpeedBoost(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.size = (45, 45)
        self.speed = PIPE_SPEED_NORMAL

        try:
            original_image = pygame.image.load(os.path.join('assets', 'speed_boost_sprite.png')).convert_alpha()
            self.image = pygame.transform.smoothscale(original_image, self.size)
            
        except pygame.error:
            self.image = pygame.Surface(self.size, pygame.SRCALPHA)
            pygame.draw.circle(self.image, (255, 255, 0), (self.size[0]//2, self.size[1]//2), self.size[0]//2) 

        self.rect = self.image.get_rect(center=(x, y))

    def update(self):
        self.rect.x -= current_pipe_speed
        if self.rect.right < 0:
            self.kill()

# --- 4. SETTINGS & PAUSE MENUS ---

def settings_menu():
    global FPS, SCREEN, SCREEN_WIDTH, SCREEN_HEIGHT
    
    # Store initial width and height before any fullscreen changes
    if SCREEN.get_flags() & pygame.FULLSCREEN:
        initial_flags = pygame.FULLSCREEN | pygame.HWSURFACE | pygame.DOUBLEBUF
        fullscreen_active = True
    else:
        initial_flags = 0
        fullscreen_active = False

    def update_display(new_flags):
        # FIX: Use 'global' for the SCREEN variable
        global SCREEN
        SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), new_flags)

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return 
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                # --- Fullscreen Button Toggle ---
                fs_rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, 150, 300, 50)
                if fs_rect.collidepoint(mouse_pos):
                    if fullscreen_active:
                        update_display(0) # Turn off fullscreen
                        fullscreen_active = False
                    else:
                        update_display(pygame.FULLSCREEN) # Turn on fullscreen
                        fullscreen_active = True
                
                # --- Graphics Setting Buttons ---
                low_rect = pygame.Rect(SCREEN_WIDTH * 0.25 - 50, 300, 100, 40)
                high_rect = pygame.Rect(SCREEN_WIDTH * 0.5 - 50, 300, 100, 40)
                extreme_rect = pygame.Rect(SCREEN_WIDTH * 0.75 - 50, 300, 100, 40)
                
                if low_rect.collidepoint(mouse_pos):
                    FPS = 30
                elif high_rect.collidepoint(mouse_pos):
                    FPS = 60
                elif extreme_rect.collidepoint(mouse_pos):
                    FPS = 90
                
                # --- Back Button ---
                back_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, 400, 200, 50)
                if back_rect.collidepoint(mouse_pos):
                    return

        # --- Drawing ---
        SCREEN.fill(DARK_GRAY)
        
        # Title
        draw_text(SCREEN, "SETTINGS", 72, WHITE, SCREEN_WIDTH // 2, 50)
        
        # --- Fullscreen Button ---
        fs_text = "FULLSCREEN: ON" if fullscreen_active else "FULLSCREEN: OFF"
        fs_rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, 150, 300, 50)
        create_button(SCREEN, fs_rect, fs_text, 36, LIGHT_GRAY, GRAY, BLACK, mouse_pos)
        
        # --- Graphics Quality Buttons ---
        draw_text(SCREEN, "GRAPHICS QUALITY", 48, WHITE, SCREEN_WIDTH // 2, 250)
        
        # Low Button
        low_rect = pygame.Rect(SCREEN_WIDTH * 0.25 - 50, 300, 100, 40)
        create_button(SCREEN, low_rect, "LOW (30 FPS)", 30, (200, 100, 100), (255, 150, 150), BLACK, mouse_pos)
        
        # High Button
        high_rect = pygame.Rect(SCREEN_WIDTH * 0.5 - 50, 300, 100, 40)
        high_color = (100, 200, 100) if FPS == 60 else LIGHT_GRAY 
        high_hover_color = (150, 255, 150) if FPS == 60 else GRAY
        create_button(SCREEN, high_rect, "HIGH (60 FPS)", 30, high_color, high_hover_color, BLACK, mouse_pos)
        
        # Extreme Button
        extreme_rect = pygame.Rect(SCREEN_WIDTH * 0.75 - 50, 300, 100, 40)
        extreme_color = (100, 100, 200) if FPS == 90 else LIGHT_GRAY
        extreme_hover_color = (150, 150, 255) if FPS == 90 else GRAY
        create_button(SCREEN, extreme_rect, "EXTREME (90 FPS)", 30, extreme_color, extreme_hover_color, BLACK, mouse_pos)
        
        # --- Back Button ---
        back_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, 400, 200, 50)
        create_button(SCREEN, back_rect, "BACK", 40, LIGHT_GRAY, GRAY, BLACK, mouse_pos)

        pygame.display.flip()
        pygame.time.Clock().tick(FPS) 


def pause_menu(current_screen):
    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        
        # Define button rects for collision checking
        resume_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 40, 200, 60)
        settings_center_x = SCREEN_WIDTH // 2 - 80
        settings_center_y = SCREEN_HEIGHT // 2 + 70
        settings_rect = pygame.Rect(settings_center_x - 30, settings_center_y - 30, 60, 60)
        quit_center_x = SCREEN_WIDTH // 2 + 80
        quit_center_y = SCREEN_HEIGHT // 2 + 70
        quit_rect = pygame.Rect(quit_center_x - 40, quit_center_y - 30, 80, 60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 'quit' # Quits the entire game
            if event.type == pygame.KEYDOWN:
                # Resume on P or ESC press
                if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                    return 'resume' # Exit pause menu

            if event.type == pygame.MOUSEBUTTONDOWN:
                # Check Resume Button
                if resume_rect.collidepoint(mouse_pos):
                    return 'resume'
                # Check Settings Button (Gear)
                elif settings_rect.collidepoint(mouse_pos):
                    settings_menu()
                # Check Quit to Menu Button
                elif quit_rect.collidepoint(mouse_pos):
                    return 'menu' # Return to main menu

        # --- Drawing (Draw game state, then overlay pause screen) ---
        SCREEN.blit(current_screen, (0, 0)) # Draw the frozen game screen
        
        # Create a semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150)) # Black with 50% opacity
        SCREEN.blit(overlay, (0, 0))
        
        # Title
        draw_text(SCREEN, "PAUSED", 72, WHITE, SCREEN_WIDTH // 2, 100)
        
        # Resume Button (Y: 210)
        create_button(SCREEN, resume_rect, "RESUME (P)", 40, LIGHT_GRAY, GRAY, BLACK, mouse_pos)

        # Settings Button (Y: 340)
        
        # Draw the button background
        create_button(SCREEN, settings_rect, "", 1, LIGHT_GRAY, GRAY, BLACK, mouse_pos)
        draw_gear_icon(SCREEN, BLACK, settings_center_x, settings_center_y, 25)
        
        draw_text(SCREEN, "SETTINGS", 30, WHITE, settings_center_x, settings_center_y + 50)
        
        # Quit to Menu Button (Y: 340)
        create_button(SCREEN, quit_rect, "QUIT", 40, (200, 100, 100), (255, 150, 150), BLACK, mouse_pos)
        
        draw_text(SCREEN, "MAIN MENU", 30, WHITE, quit_center_x, quit_center_y + 50)

        pygame.display.flip()
        pygame.time.Clock().tick(FPS)

# --- 5. MAIN GAME FUNCTIONS ---

def main_menu():
    
    try:
        # Placeholder/default image name used from original code
        menu_background_img = pygame.image.load(os.path.join('assets', 'G4Dr2J-W0AArmmz.jpeg')).convert()
        menu_background_img = pygame.transform.smoothscale(menu_background_img, (SCREEN_WIDTH, SCREEN_HEIGHT))
    except pygame.error:
        menu_background_img = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        menu_background_img.fill(WHITE)
    
    # Play Button properties
    button_radius = 50
    button_center_x = SCREEN_WIDTH // 2
    button_center_y = SCREEN_HEIGHT * 0.75 
    start_button_rect = pygame.Rect(0, 0, button_radius * 2, button_radius * 2)
    start_button_rect.center = (button_center_x, button_center_y)

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        button_hover = start_button_rect.collidepoint(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if button_hover:
                    # game_loop returns 'menu' or 'quit'. 'restart' is handled internally.
                    status = game_loop(initial_freeze=True)
                    if status == 'quit':
                        return # Exit main menu loop and shut down
                    # If status is 'menu', we simply continue the main_menu loop
                    
            # Allow ESC to quit game from main menu
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                 pygame.quit()
                 sys.exit()

        SCREEN.blit(menu_background_img, (0, 0))

        # --- Draw 3D-effect Play Button ---
        shadow_offset = 5 if not button_hover else 3
        pygame.draw.circle(SCREEN, DARK_GRAY, 
                           (button_center_x + shadow_offset, button_center_y + shadow_offset), 
                           button_radius + shadow_offset // 2)
        
        button_color = LIGHT_GRAY if button_hover else GRAY
        pygame.draw.circle(SCREEN, button_color, 
                           (button_center_x, button_center_y), 
                           button_radius)
        
        highlight_offset = -3 if not button_hover else -2
        pygame.draw.circle(SCREEN, WHITE, 
                           (button_center_x + highlight_offset, button_center_y + highlight_offset), 
                           button_radius * 0.9)
        
        draw_text(SCREEN, "PLAY", 48, BLACK, button_center_x, button_center_y)
        
        pygame.display.flip()
        pygame.time.Clock().tick(FPS)


def game_loop(initial_freeze=False):
    
    global SCREEN, current_pipe_speed, FPS
    
    clock = pygame.time.Clock()
    
    # Outer loop for continuous restarts. It only breaks on 'quit' or 'menu'.
    while True: 
        # --- Initialization (Happens on every restart) ---
        all_sprites = pygame.sprite.Group()
        pipe_group = pygame.sprite.Group()
        powerup_group = pygame.sprite.Group() 
        speedboost_group = pygame.sprite.Group() 
        
        robot = RedRobot()
        all_sprites.add(robot)
        
        score = 0
        game_active = True
        pipe_timer = 0
        pipe_frequency = 1500 # milliseconds
        
        # Power-Up Variables
        POWER_RUN_ACTIVE = False
        POWER_RUN_DURATION = 10000 
        power_run_start_time = 0
        pipe_gap_normal = 200 
        pipe_gap_power = 300  
        current_pipe_gap = pipe_gap_normal
        
        # Speed Boost Variables
        SPEED_BOOST_ACTIVE = False
        SPEED_BOOST_DURATION = 2000 
        speed_boost_start_time = 0
        
        # Game State Flags
        game_started = not initial_freeze
        paused = False
        
        # Ensure speed is reset for the new game
        current_pipe_speed = PIPE_SPEED_NORMAL 

        # Pipe creation helper function (defined here for scope access to game variables)
        def create_pipes():
            gap_center = random.randint(int(SCREEN_HEIGHT * 0.4), int(SCREEN_HEIGHT * 0.7))
            pipe_gap = current_pipe_gap 
            
            top_pipe = Pipe(SCREEN_WIDTH, gap_center - pipe_gap // 2, 1)
            bottom_pipe = Pipe(SCREEN_WIDTH, gap_center + pipe_gap // 2, -1)
            
            pipe_group.add(top_pipe, bottom_pipe)
            all_sprites.add(top_pipe, bottom_pipe)

            # 12% CHANCE TO SPAWN EITHER POWERUP
            spawn_check = random.randint(1, 100)
            
            if spawn_check <= 12 and not SPEED_BOOST_ACTIVE: 
                if random.choice([True, False]): 
                    if not POWER_RUN_ACTIVE:
                        powerup = PowerUp(SCREEN_WIDTH, gap_center)
                        powerup_group.add(powerup)
                        all_sprites.add(powerup)
                else:
                    speedboost = SpeedBoost(SCREEN_WIDTH, gap_center)
                    speedboost_group.add(speedboost)
                    all_sprites.add(speedboost)

        def draw_speed_lines():
            if SPEED_BOOST_ACTIVE:
                for _ in range(30): 
                    x = random.randint(0, SCREEN_WIDTH)
                    y = random.randint(0, SCREEN_HEIGHT)
                    pygame.draw.line(SCREEN, WHITE, (x, y), (x - 20, y), 2)
        # --- End Initialization ---
        
        
        # Inner loop for active play and game-over screens
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit' # Quit game
                    
                if event.type == pygame.KEYDOWN:
                    if game_active:
                        if event.key == pygame.K_SPACE:
                            if game_started and not paused:
                                robot.flap()
                        
                        if event.key == pygame.K_RETURN and not game_started:
                            game_started = True 
                        
                        if event.key == pygame.K_p and game_started:
                            # Pause menu logic
                            current_screen = SCREEN.copy() 
                            pause_status = pause_menu(current_screen) 
                            
                            if pause_status == 'menu':
                                return 'menu' # Quit back to main menu
                            elif pause_status == 'quit':
                                return 'quit' # Quit entire application
                    
                    # FIX APPLIED: When game is over, pressing space breaks the inner loop,
                    # which triggers the outer loop to start a new game (restart).
                    if event.key == pygame.K_SPACE and not game_active:
                        running = False # Break inner loop to restart the game
                    

            if game_active:
                time_now = pygame.time.get_ticks()
                
                if game_started:
                    # --- Game Logic ---
                    
                    if SPEED_BOOST_ACTIVE:
                        current_pipe_speed = PIPE_SPEED_BOOST
                        if time_now - speed_boost_start_time > SPEED_BOOST_DURATION:
                            SPEED_BOOST_ACTIVE = False
                            current_pipe_speed = PIPE_SPEED_NORMAL
                    else:
                        current_pipe_speed = PIPE_SPEED_NORMAL 

                    if POWER_RUN_ACTIVE and not SPEED_BOOST_ACTIVE: 
                        current_pipe_gap = pipe_gap_power
                        if time_now - power_run_start_time > POWER_RUN_DURATION:
                            POWER_RUN_ACTIVE = False
                            robot.set_power_state(False) 
                            current_pipe_gap = pipe_gap_normal
                    elif not POWER_RUN_ACTIVE and not SPEED_BOOST_ACTIVE:
                        current_pipe_gap = pipe_gap_normal

                    if time_now > pipe_timer:
                        create_pipes()
                        pipe_timer = time_now + pipe_frequency

                    pipe_group.update()
                    powerup_group.update()
                    speedboost_group.update()
                    
                    # Collisions and Scoring
                    powerup_hit = pygame.sprite.spritecollide(robot, powerup_group, True)
                    if powerup_hit and not POWER_RUN_ACTIVE:
                        POWER_RUN_ACTIVE = True
                        robot.set_power_state(True) 
                        power_run_start_time = time_now

                    speedboost_hit = pygame.sprite.spritecollide(robot, speedboost_group, True)
                    if speedboost_hit and not SPEED_BOOST_ACTIVE:
                        SPEED_BOOST_ACTIVE = True
                        speed_boost_start_time = time_now

                    if pygame.sprite.spritecollide(robot, pipe_group, False):
                        if not SPEED_BOOST_ACTIVE: 
                            game_active = False

                    for pipe in pipe_group:
                        if not pipe.scored and pipe.rect.right < robot.rect.centerx and not SPEED_BOOST_ACTIVE:
                            score += 0.5 
                            pipe.scored = True
                    
                robot_crashed = robot.update(game_started and not paused) 
                if robot_crashed:
                    game_active = False

                # --- Drawing ---
                if SPEED_BOOST_ACTIVE:
                    SCREEN.fill(SPEED_BLUE)
                    draw_speed_lines()
                elif POWER_RUN_ACTIVE:
                    SCREEN.fill(POWER_RED)
                else:
                    SCREEN.fill(SKY_BLUE)
                
                pipe_group.draw(SCREEN) 
                powerup_group.draw(SCREEN)
                speedboost_group.draw(SCREEN)
                SCREEN.blit(robot.image, robot.draw_rect) 

                # Display HUD
                draw_text(SCREEN, f"Score: {int(score // 1)}", 36, BLACK, 10 + 50, 20)

                if SPEED_BOOST_ACTIVE:
                    time_left = (SPEED_BOOST_DURATION - (time_now - speed_boost_start_time)) // 1000 + 1
                    draw_text(SCREEN, f"SPEED BOOST (IMMUNE): {time_left}s", 36, WHITE, SCREEN_WIDTH - 150, 20)
                elif POWER_RUN_ACTIVE:
                    time_left = (POWER_RUN_DURATION - (time_now - power_run_start_time)) // 1000 + 1
                    draw_text(SCREEN, f"POWER RUN: {time_left}s", 36, WHITE, SCREEN_WIDTH - 150, 20)
                
                # Pause Instruction
                if game_started:
                     draw_text(SCREEN, "P: PAUSE", 24, BLACK, SCREEN_WIDTH - 50, SCREEN_HEIGHT - 20)
                
                # Display "Press Enter to Start" message if frozen
                if not game_started:
                    press_enter_text = pygame.font.Font(None, 36).render("Press ENTER to Start Jumping", True, BLACK)
                    press_enter_rect = press_enter_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
                    overlay = pygame.Surface(press_enter_text.get_size(), pygame.SRCALPHA)
                    overlay.fill((255, 255, 255, 128))
                    SCREEN.blit(overlay, press_enter_rect)
                    SCREEN.blit(press_enter_text, press_enter_rect)


            else: # Game Over state
                current_pipe_speed = PIPE_SPEED_NORMAL
                
                SCREEN.fill(BLACK)
                draw_text(SCREEN, "GLITCH RUN OVER", 72, (255, 0, 0), SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3)
                draw_text(SCREEN, f"Final Score: {int(score // 1)}", 36, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
                draw_text(SCREEN, "Press SPACE to Restart", 36, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50)


            pygame.display.flip()
            clock.tick(FPS) 
        
        # If the inner loop breaks (i.e., running = False), the outer 'while True' loop
        # iterates again, which effectively RESTARTS the game by re-initializing all variables.
        # It only exits the function (and the outer loop) if 'quit' or 'menu' is returned from the pause menu.

# --- Execution ---
if __name__ == '__main__':
    
    # Loop back to main_menu until 'quit' is returned
    main_menu() 
    
    # Final shutdown
    pygame.quit()
    sys.exit()