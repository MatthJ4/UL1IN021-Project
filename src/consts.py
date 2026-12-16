import pygame
pygame.init()


# Colors
COLOR_GREY = (200, 200, 200)
COLOR_DARK_GREY = (150, 150, 150)

# Screen & scale
SCREEN_INFO = pygame.display.Info()
S_WIDTH = screen_info.current_w
S_HEIGHT = screen_info.current_h

UI_SCALE_X = S_WIDTH / 1920
UI_SCALE_Y = S_HEIGHT / 1080

SCREEN = pygame.display.set_mode((S_WIDTH, S_HEIGHT))

# Volume settings

SPEAKER = 12