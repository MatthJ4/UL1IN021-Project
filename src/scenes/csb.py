"""Create Sound Bank menu"""
import os
import pygame
from src.ui.button import Button
from src.scenes.tables import Tables
from src import settings
from src.assets import red_cross
import sqlite3

class Csb:
    """Create Sound Bank Popup
    Arg: scm: current scene manager"""
    def __init__(self, scm, app):
        self.scm = scm
        self.app = app
        sx = settings.scalex
        sy = settings.scaley
        self.font = pygame.font.SysFont("arial", int(36 * sy))
        self.octave_list = ["D0", "D1", "D2", "D3", "D4", "D5"]
        self.octave_dic = {"D0": None, "D1": None, "D2": None, "D3": None, "D4": None, "D5": None}
        self.nom = "" # nom de la banque, ecrit au clavier

        # la fenetre du popup, au centre de l'ecran
        self.draw_window = pygame.Rect(0, 0, 900*sx, 980*sy)
        self.draw_window.center = (settings.s_width // 2, settings.s_height // 2)
        x = self.draw_window.centerx
        y = self.draw_window.y
        # note=note : sinon tous les boutons utilisent la derniere note (B)
        self.octave_buttons = {}
        for n in range(len(self.octave_list)):
            octave = self.octave_list[n]
            self.octave_buttons[octave] = Button(x, y + (120 + n*90)*sy, lambda octave=octave: self.select_table(octave), text=f"Select table for octave : {octave}")
        self.cross = Button(self.draw_window.right - red_cross.get_width() - 10, y + 10, lambda: self.leave(), image=red_cross)
        self.name_rect = pygame.Rect(0, 0, 600*sx, 60*sy)
        self.name_rect.center = (x, y + 800*sy)
        self.create_button = Button(x, y + 910*sy, lambda: self.create_bank(self.nom), text="Create sound bank")
        self.popup = None # popup Tables, ouvert quand on choisit une table

    def draw(self, events):
        """Draw sound bank creation popup"""
        if self.popup:
            self.popup.draw(events)
            return
        pygame.draw.rect(settings.screen, settings.dark_grey, self.draw_window)
        for btn in self.octave_buttons.values():
            btn.update(events)
        self.draw_name(events)
        if None not in self.octave_dic.values() and self.nom != "":
            self.create_button.update(events)
        self.cross.update(events)

    def draw_name(self, events):
        """Case pour ecrire le nom de la banque"""
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    self.nom = self.nom[:-1]
                elif event.unicode.isprintable() and len(self.nom) < 20:
                    self.nom += event.unicode
        pygame.draw.rect(settings.screen, "white", self.name_rect)
        texte = self.font.render("Nom : " + self.nom, True, "black")
        settings.screen.blit(texte, texte.get_rect(midleft=(self.name_rect.x + 10, self.name_rect.centery)))

    def leave(self):
        """Popup remover button action"""
        self.app.ispopupcsb = False

    def select_table(self, octave):
        """Open the table list for this octave"""
        self.popup = Tables(f"Table for octave {octave}",
                            lambda idtable, name: self.set_table(octave, idtable, name),
                            self.close_popup)

    def set_table(self, octave, idtable, name):
        """Adds the selected table's id to the octave_dic"""
        self.octave_dic[octave] = idtable
        self.octave_buttons[octave].text = f"{octave} : {name}"

    def close_popup(self):
        self.popup = None

    def create_bank(self, name):
        os.makedirs("database", exist_ok=True)
        conn = sqlite3.connect("database/sb.db")
        cursor = conn.cursor()
        cursor.execute("""CREATE TABLE IF NOT EXISTS soundbank(
        idbank INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL)""")
        # une banque = une table de sons par octave
        cursor.execute("""CREATE TABLE IF NOT EXISTS banktables(
        idbank INTEGER,
        octave TEXT,
        idtable INTEGER,
        PRIMARY KEY (idbank, octave),
        FOREIGN KEY (idbank) REFERENCES soundbank(idbank),
        FOREIGN KEY (idtable) REFERENCES soundtable(idtable))""")
        cursor.execute("INSERT INTO soundbank (name) VALUES (?)", (name,))
        idbank = cursor.lastrowid # id de la banque qu'on vient d'ajouter
        for octave, idtable in self.octave_dic.items():
            cursor.execute("INSERT INTO banktables (idbank, octave, idtable) VALUES (?, ?, ?)", (idbank, octave, idtable))
        conn.commit()
        conn.close()
        self.app.info_palier = "Banque : " + name
        self.leave()