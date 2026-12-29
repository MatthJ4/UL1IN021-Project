"""Create Sound Bank menu"""
import os
import pygame
from src.ui.button import Button
from src.ui.fichier import choisir_wav
from src import settings
from src.assets import red_cross
import sqlite3

class Csk:
    """The main app
    Arg: scm: current scene manager"""
    def __init__(self, scm, app):
        self.scm = scm
        self.app = app
        sx = settings.scalex
        sy = settings.scaley
        self.font = pygame.font.SysFont("arial", int(36 * sy))
        self.note_list = ["C","D","E","F","G","A","B"]
        self.file_dic = {"C": None, "D": None, "E": None, "F": None, "G": None, "A": None, "B": None}
        self.nom = "" # nom de la banque, ecrit au clavier

        # la fenetre du popup, au centre de l'ecran
        self.draw_window = pygame.Rect(0, 0, 900*sx, 980*sy)
        self.draw_window.center = (settings.s_width // 2, settings.s_height // 2)
        x = self.draw_window.centerx
        y = self.draw_window.y
        # note=note : sinon tous les boutons utilisent la derniere note (B)
        self.note_buttons = {}
        for n in range(len(self.note_list)):
            note = self.note_list[n]
            self.note_buttons[note] = Button(x, y + (120 + n*90)*sy, lambda note=note: self.select_file(note), text=f"Select file for note {note}")
        self.cross = Button(self.draw_window.right - red_cross.get_width() - 10, y + 10, lambda: self.leave(), image=red_cross)
        self.name_rect = pygame.Rect(0, 0, 600*sx, 60*sy)
        self.name_rect.center = (x, y + 800*sy)
        self.create_button = Button(x, y + 910*sy, lambda: self.create_table(self.nom), text="Create sound table")

    def draw(self, events):
        """Draw sound bank creation popup"""   
        pygame.draw.rect(settings.screen, settings.dark_grey, self.draw_window) 
        for btn in self.note_buttons.values():
            btn.update(events)
        self.draw_name(events)
        if None not in self.file_dic.values() and self.nom != "":
            self.create_button.update(events)
        self.cross.update(events)

    def draw_name(self, events):
        """Case pour ecrire le nom de la banque (avant c'etait une fenetre tkinter a part)"""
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
        self.app.ispopupcsk = False

    def select_file(self, note):
        """If a file is selected adds it to the notes_dic"""
        self.app.couper_son()
        filename = choisir_wav(f"Select a file for {note}")
        if filename:
            self.file_dic[note] = filename
            self.note_buttons[note].text = f"{note} : {os.path.basename(filename)}"

    def create_table(self, name):
        os.makedirs("database", exist_ok=True)
        conn = sqlite3.connect("database/sb.db")
        cursor = conn.cursor()
        cursor.execute("""CREATE TABLE IF NOT EXISTS soundbank(
        idbank INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL)""")
        cursor.execute("""CREATE TABLE IF NOT EXISTS sounds(
        idsound INTEGER PRIMARY KEY AUTOINCREMENT,
        idbank INTEGER,
        soundaccess TEXT,
        FOREIGN KEY (idbank) REFERENCES soundbank(idbank))""")
        cursor.execute("INSERT INTO soundbank (name) VALUES (?)", (name,))
        idbank = cursor.lastrowid # id de la banque qu'on vient d'ajouter
        for file in self.file_dic.values():
            cursor.execute("INSERT INTO sounds (idbank, soundaccess) VALUES (?, ?)", (idbank, file))
        conn.commit()
        conn.close()
        self.app.info_palier = "Banque : " + name
        self.leave()
