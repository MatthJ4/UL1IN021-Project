"""Popup to choose a sound table"""
import os
import pygame
import sqlite3
from src.ui.button import Button
from src import settings
from src.assets import red_cross

PAR_PAGE = 7 # nb de tables affichees en meme temps


def get_tables():
    """Renvoie la liste des tables enregistrees : [(idtable, name), ...]"""
    os.makedirs("database", exist_ok=True)
    conn = sqlite3.connect("database/sb.db")
    conn.execute("""CREATE TABLE IF NOT EXISTS soundtable(
    idtable INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL)""")
    tables = conn.execute("SELECT idtable, name FROM soundtable ORDER BY name").fetchall()
    conn.close()
    return tables


class Tables:
    """Choose Sound Table Popup
    Args: titre: texte en haut de la fenetre
          choisir: fonction appelee avec (idtable, name) de la table cliquee
          fermer: fonction qui ferme le popup"""
    def __init__(self, titre, choisir, fermer):
        sx = settings.scalex
        sy = settings.scaley
        self.font = pygame.font.SysFont("arial", int(36 * sy))
        self.titre = titre
        self.choisir = choisir
        self.fermer = fermer
        self.page = 0

        self.draw_window = pygame.Rect(0, 0, 900*sx, 980*sy)
        self.draw_window.center = (settings.s_width // 2, settings.s_height // 2)
        x = self.draw_window.centerx
        y = self.draw_window.y

        tables = get_tables()
        # on decoupe les boutons en pages de PAR_PAGE
        self.pages = []
        for debut in range(0, len(tables), PAR_PAGE):
            boutons = []
            for n, (idtable, name) in enumerate(tables[debut:debut + PAR_PAGE]):
                action = lambda idtable=idtable, name=name: self.select(idtable, name)
                boutons.append(Button(x, y + (180 + n*90)*sy, action, text=f"{name} (n°{idtable})"))
            self.pages.append(boutons)

        self.previous = Button(x - 200*sx, y + 900*sy, lambda: self.change_page(-1), text="Previous")
        self.next = Button(x + 200*sx, y + 900*sy, lambda: self.change_page(1), text="Next")
        self.cross = Button(self.draw_window.right - red_cross.get_width() - 10, y + 10, self.fermer, image=red_cross)

    def draw(self, events):
        """Draw the table list"""
        pygame.draw.rect(settings.screen, settings.dark_grey, self.draw_window)
        self.draw_text(self.titre, 80)
        if not self.pages:
            self.draw_text("No sound table yet, create one first", 450)
        else:
            # on garde la page : un clic sur Next ne doit pas toucher la page suivante
            page = self.page
            for btn in self.pages[page]:
                btn.update(events)
            if page > 0:
                self.previous.update(events)
            if page < len(self.pages) - 1:
                self.next.update(events)
        self.cross.update(events)

    def draw_text(self, texte, hauteur):
        surface = self.font.render(texte, True, "black")
        centre = (self.draw_window.centerx, self.draw_window.y + hauteur*settings.scaley)
        settings.screen.blit(surface, surface.get_rect(center=centre))

    def change_page(self, sens):
        self.page = min(max(self.page + sens, 0), len(self.pages) - 1)

    def select(self, idtable, name):
        self.choisir(idtable, name)
        self.fermer()
