import pygame
from src import settings

class Button:
    def __init__(self, x, y, action, image=None, text=None):
        self.font = pygame.font.SysFont("arial", int(40 * settings.scaley))
        self.text = text
        self.x = x
        self.y = y
        self.action = action
        if image:
            self.image = pygame.image.load(image).convert_alpha()
            w, h = image.get_size() 
            self.image = pygame.transform.smoothscale(image, (int(w * settings.scaley), int(h * settings.scaley)))
        else:
            self.image = None
        
    def update(self, events):
        """Update Button"""
        mouse = pygame.mouse.get_pos()
        if self.text:
            text_surface = self.font.render(self.text, True, (255,255,255))
            text_rect = text_surface.get_rect(center=(self.x, self.y))
            if text_rect.collidepoint(mouse):  
                pygame.draw.rect(settings.screen, "blue", text_rect)
            else:
                pygame.draw.rect(settings.screen, "black", text_rect)
            settings.screen.blit(text_surface, text_rect)
        if self.image:
            settings.screen.blit(self.image, (self.x, self.y))
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and text_rect.collidepoint(mouse):
                self.action()