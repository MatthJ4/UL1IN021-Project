import pygame
#On init que les diplay/font de pygame pour pas avoi de doublon avec sounddevice
pygame.display.init()
pygame.font.init()
screen_info = pygame.display.Info()
s_width = screen_info.current_w
s_height = screen_info.current_h
scalex = s_width / 1920
scaley = s_height / 1080
screen = pygame.display.set_mode((s_width, s_height))
grey = (200, 200, 200)
dark_grey = (150, 150, 150)
SPEAKER = 12