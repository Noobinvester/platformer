import pygame


pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
GREEN = (0, 200, 0)

# Physics
GRAVITY = 0.5
JUMP_STRENGTH = -12
MAX_FALL_SPEED = 15

# Create window
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Platformer with Sprites!")

# Player Class
class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 64  # 32 * 2 (scaled up)
        self.height = 64
        self.velocity_x = 0
        self.velocity_y = 0
        self.speed = 5
        self.on_ground = False
        self.facing_right = True
        self.current_animation = "idle"
        self.current_frame = 0  # Which frame of animation (0-10 or 0-11)
        self.frame_counter = 0  # Counts game loops before changing frame
        self.animation_speed = 8  # Change frame every 8 loops
                
        # Load sprite sheet
        idle_sheet = pygame.image.load("assets/NinjaFrog/idle.png").convert_alpha()
        run_sheet = pygame.image.load("assets/NinjaFrog/run.png").convert_alpha()

        
        # Extract just the FIRST frame for now (we'll add animation next)
        self.image = self.extract_frame(idle_sheet, 0, 32, 32)
        
        self.rect = self.image.get_rect()
        self.rect.x = self.x
        self.rect.y = self.y

        self.idle_frames = []
        for i in range(11):  # 11 idle frames
            frame = self.extract_frame(idle_sheet, i, 32, 32)
            self.idle_frames.append(frame)
        

        self.run_frames = []
        for i in range(12):
            frame = self.extract_frame(run_sheet, i, 32, 32)
            self.run_frames.append(frame)
    
    def extract_frame(self, sheet, frame_number, frame_width, frame_height):
        """Extract a single frame from a sprite sheet"""
        frame = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
        frame.blit(sheet, (0, 0), (frame_number * frame_width, 0, frame_width, frame_height))
        # Scale up 2x for better visibility
        frame = pygame.transform.scale(frame, (frame_width * 2, frame_height * 2))
        return frame
    
    def handle_input(self, keys):
        # Horizontal movement
        self.velocity_x = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.velocity_x = -self.speed
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.velocity_x = self.speed
            self.facing_right = True
        
        # Jumping
        if keys[pygame.K_SPACE] and self.on_ground:
            self.velocity_y = JUMP_STRENGTH
            self.on_ground = False
    
    def update(self, platforms):
        if self.velocity_x != 0:
            self.current_animation = "run"
        else:
            self.current_animation = "idle"
        # Apply gravity
        self.velocity_y += GRAVITY
        if self.velocity_y > MAX_FALL_SPEED:
            self.velocity_y = MAX_FALL_SPEED
        # Advance frame counter
        self.frame_counter += 1
        if self.frame_counter >= self.animation_speed:
            self.frame_counter = 0
            self.current_frame += 1
        if self.current_animation == "idle":
            if self.current_frame >= 11:
                self.current_frame = 0
        elif self.current_animation == "run":
            if self.current_frame >= 12:  # How many run frames?
                self.current_frame = 0

        # Move
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        
        # Collision with platforms
        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform):
                if self.velocity_y > 0:  # Falling
                    self.rect.bottom = platform.top
                    self.on_ground = True
                    self.velocity_y = 0
                elif self.velocity_y < 0:  # Jumping
                    self.rect.top = platform.bottom
                    self.velocity_y = 0
        
        # Keep on screen
        if self.rect.x < 0:
            self.rect.x = 0
        if self.rect.x > SCREEN_WIDTH - self.width:
            self.rect.x = SCREEN_WIDTH - self.width
    
    def draw(self, screen):
        # In draw(), pick the correct frame from the correct animation
        if self.current_animation == "idle":
            self.image = self.idle_frames[self.current_frame]
        elif self.current_animation == "run":
            self.image = self.run_frames[self.current_frame]
        # Flip sprite if facing left
        if self.facing_right:
            screen.blit(self.image, self.rect)
        else:
            flipped = pygame.transform.flip(self.image, True, False)
            screen.blit(flipped, self.rect)

# Platform Class
class Platform:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = GREEN
    
    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)

# Create game objects


LEVEL_1 = [
    # (x, y, width, height, type)
    (0, 560, 800, 40, "ground"),      # Ground
    (100, 480, 150, 20, "normal"),    # First platform
    (300, 400, 120, 20, "normal"),    # Second platform
    (500, 320, 100, 20, "normal"),    # Third platform
    (250, 120, 100, 20, "normal"),     
    (350, 40, 100, 20, "normal"),
    # Add more!
]
platforms = []
for plat_data in LEVEL_1:
    x, y, width, height, plat_type = plat_data
    platforms.append(Platform(x, y, width, height))
# 1. Search the level data for the 'ground' type
ground_data = None
for data in LEVEL_1:
    if data[4] == "ground":
        ground_data = data
        break

if ground_data:
    ground_x, ground_y, ground_width, ground_height, _ = ground_data
    
    # 2. Calculate spawn position
    spawn_x = ground_x + 10 
    spawn_y = ground_y
    
    # 3. Instantiate the player
    player = Player(spawn_x, spawn_y)
else:
    # Handle the case where no "ground" platform is found (e.g., spawn at a default location)
    print("Error: No 'ground' platform defined in LEVEL_1.")
    player = Player(0, 0)
clock = pygame.time.Clock()
running = True

while running:
    # Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    # Input
    keys = pygame.key.get_pressed()
    player.handle_input(keys)
    
    # Update
    platform_rects = [p.rect for p in platforms]
    player.update(platform_rects)
    
    # Draw
    screen.fill(WHITE)
    
    for platform in platforms:
        platform.draw(screen)
    
    player.draw(screen)
    
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()