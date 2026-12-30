import pygame
from src import settings

class Button:
    def __init__(self, x, y, action, image=None, text=None):
        """Hyp: test and image are not None or not None at the same time"""
        self.font = pygame.font.SysFont("arial", int(40 * settings.scaley))
        self.text = text
        self.x = x
        self.y = y
        self.action = action
        self.image = image
        
    def update(self, events):
        """Update Button"""
        mouse = pygame.mouse.get_pos()
        if self.text:
            text_surface = self.font.render(self.text, True, (255,255,255))
            collision_rect = text_surface.get_rect(center=(self.x, self.y))
            if collision_rect.collidepoint(mouse):  
                pygame.draw.rect(settings.screen, "blue", collision_rect)
            else:
                pygame.draw.rect(settings.screen, "black", collision_rect)
            settings.screen.blit(text_surface, collision_rect)
        if self.image:
            collision_rect = self.image.get_rect(topleft=(self.x, self.y))
            settings.screen.blit(self.image, (self.x, self.y))
        for event in events:
            # event.pos = l'endroit exact du clic (la souris a pu bouger depuis)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and collision_rect.collidepoint(event.pos):
                self.action()
                break # un double clic ne doit pas lancer l'action 2 fois
