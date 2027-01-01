import pygame
from src import settings

class Slider:
    """Curseur horizontal pour regler une valeur entre 0 et 1 (ex : le niveau d'un effet).
    (x, y) est le debut de la barre a gauche."""

    def __init__(self, x, y, largeur, texte, valeur=0.0):
        self.rect = pygame.Rect(int(x), int(y), int(largeur), int(14 * settings.scaley))
        self.texte = texte
        self.valeur = valeur
        self.font = pygame.font.SysFont("arial", int(32 * settings.scaley))
        self.tenu = False # True tant qu'on garde le clic sur le curseur

    def regler(self, souris_x):
        """Change la valeur selon la position de la souris"""
        self.valeur = (souris_x - self.rect.x) / self.rect.width
        self.valeur = min(max(self.valeur, 0.0), 1.0) # on reste entre 0 et 1

    def update(self, events):
        """Gere la souris puis dessine le curseur"""
        # zone cliquable plus haute que la barre, sinon c'est dur de viser
        zone = self.rect.inflate(int(30 * settings.scalex), int(40 * settings.scaley))
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and zone.collidepoint(event.pos):
                self.tenu = True
                self.regler(event.pos[0]) # tout de suite, sinon un clic rapide est ignore
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.tenu = False
        if self.tenu:
            self.regler(pygame.mouse.get_pos()[0])

        # texte au dessus : "Reverb : 40 %"
        texte = self.font.render(f"{self.texte} : {int(self.valeur * 100)} %", True, (0, 0, 0))
        settings.screen.blit(texte, (self.rect.x, self.rect.y - int(45 * settings.scaley)))
        # barre grise, partie remplie en bleu, et un rond pour la poignee
        pygame.draw.rect(settings.screen, settings.dark_grey, self.rect, border_radius=7)
        rempli = pygame.Rect(self.rect.x, self.rect.y, int(self.rect.width * self.valeur), self.rect.height)
        pygame.draw.rect(settings.screen, "blue", rempli, border_radius=7)
        poignee_x = self.rect.x + int(self.rect.width * self.valeur)
        pygame.draw.circle(settings.screen, "black", (poignee_x, self.rect.centery), int(18 * settings.scaley))
