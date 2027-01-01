import os
import time
import wave
import pygame
import sounddevice as sd
from src.ui.button import Button
from src.ui.slider import Slider
from src.ui.fichier import choisir_wav
from src import settings
from src.system import micro
from src.system.capteur import Instrument, WAVEFORM_PATH, DIC_OCTAVE
from src.scenes.cst import Cst
from src.scenes.csb import Csb

NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


class App:
    """The main app
    Arg: scm: current scene manager"""
    def __init__(self, scm):
        self.scm = scm
        self.instrument = Instrument()
        self.clock = pygame.time.Clock()
        self.events = pygame.event.get()
        sx = settings.scalex
        sy = settings.scaley
        self.font = pygame.font.SysFont("arial", int(50 * sy))
        self.petite_font = pygame.font.SysFont("arial", int(32 * sy))

        # 2 parties : mode frequence a gauche, mode palier a droite
        self.partie_freq = pygame.Rect(180*sx, 80*sy, 750*sx, 560*sy)
        self.partie_palier = pygame.Rect(990*sx, 80*sy, 750*sx, 560*sy)
        x_freq = self.partie_freq.centerx
        x_palier = self.partie_palier.centerx
        self.buttons = [Button(x_freq, 280*sy, lambda: self.change_mode(False), text="Activer ce mode"),
        Button(x_freq, 420*sy, lambda: self.choisir_son_freq(), text="Choisir le son"),
        Button(x_freq, 580*sy, lambda: self.enregistrer_son(), text="Enregistrer un son"),
        Button(x_palier, 280*sy, lambda: self.change_mode(True), text="Activer ce mode"),
        Button(x_palier, 420*sy, lambda: self.open_cst(), text="Table de sons"),
        Button(x_palier, 580*sy, lambda: self.open_csb(), text="Banque de sons")]
        self.son_freq = WAVEFORM_PATH # son du mode frequence
        self.info_freq = "Son : sine.wav"
        self.info_palier = "Banque : aucune"

        # curseurs pour regler les effets (remplacent les potentiometres), au milieu en bas
        self.slider_reverb = Slider(710*sx, 780*sy, 500*sx, "Reverb")
        self.slider_chorus = Slider(710*sx, 910*sy, 500*sx, "Chorus")
        self.ispopupcst = False
        self.cst = None
        self.ispopupcsb = False
        self.csb = None

    def run(self):
        """ Main Menu run loop"""
        while True:
            self.events = pygame.event.get()
            for event in self.events:
                if event.type == pygame.QUIT:
                    self.scm.current_scene = "quit"
                    self.instrument.close()
                    
            if self.scm.current_scene != "main":
                return self.scm.current_scene
            
            settings.screen.fill(settings.grey)
            if self.ispopupcst:
                self.cst.draw(self.events)
            elif self.ispopupcsb:
                self.csb.draw(self.events)
            else:
                self.dessiner_partie(self.partie_freq, "Mode frequence", not self.instrument.mode, self.info_freq)
                self.dessiner_partie(self.partie_palier, "Mode palier", self.instrument.mode, self.info_palier)
                self.dessiner_note()
                for btn in self.buttons:
                    btn.update(self.events)
                self.slider_reverb.update(self.events)
                self.slider_chorus.update(self.events)
            # on donne la valeur des curseurs a l'instrument
            self.instrument.niveau_reverb = self.slider_reverb.valeur
            self.instrument.niveau_chorus = self.slider_chorus.valeur
            self.instrument.update()

            pygame.display.flip()
            self.clock.tick(240)

    def dessiner_partie(self, rect, titre, actif, info):
        """Dessine le cadre d'un mode, en vert si c'est le mode actif"""
        if actif:
            couleur = (0, 140, 0)
            titre = titre + " (actif)"
        else:
            couleur = settings.dark_grey
        pygame.draw.rect(settings.screen, couleur, rect, 5)
        texte = self.font.render(titre, True, "black")
        settings.screen.blit(texte, texte.get_rect(center=(rect.centerx, rect.y + 80*settings.scaley)))
        texte = self.petite_font.render(info, True, "black")
        settings.screen.blit(texte, texte.get_rect(center=(rect.centerx, rect.y + 430*settings.scaley)))

    def dessiner_note(self):
        """Affiche ce qui est joue : le nom de la note (mode palier) ou la frequence (mode frequence)"""
        if not self.instrument.playing:
            info = "silence"
        elif self.instrument.mode:
            if self.instrument.note is None: # la note n'est pas encore choisie
                info = "..."
            else:
                note = self.instrument.note # 0 = C4, 1 = C#4, ... et 12 = C5
                octave = 4 + note // 12 + self.instrument.octave
                info = NOTES[note % 12] + str(octave)
        else:
            info = str(int(self.instrument.freq * DIC_OCTAVE[self.instrument.octave])) + " Hz"
        texte = self.petite_font.render("Note : " + info, True, "black")
        settings.screen.blit(texte, texte.get_rect(center=(settings.s_width // 2, 685*settings.scaley)))

    def open_cst(self):
        self.cst = Cst(self.scm, self)
        self.ispopupcst = True

    def open_csb(self):
        self.csb = Csb(self.scm, self)
        self.ispopupcsb = True

    def change_mode(self, palier):
        """palier: True = mode palier, False = mode frequence"""
        self.instrument.mode = palier
        # le son choisi est seulement pour le mode frequence, le mode palier garde sine.wav
        if palier:
            self.instrument.charger_son(WAVEFORM_PATH)
        else:
            if not os.path.exists(self.son_freq): # fichier supprime ou cle USB retiree
                self.son_freq = WAVEFORM_PATH
                self.info_freq = "Son : sine.wav"
            self.instrument.charger_son(self.son_freq)

    def couper_son(self):
        """Coupe la note, sinon elle reste bloquee pendant qu'on choisit un fichier"""
        self.instrument.playing = False
        self.instrument.note = None

    def choisir_son_freq(self):
        """Choisir le son du mode frequence (une onde comme sine.wav, ou un enregistrement)"""
        self.couper_son()
        chemin = choisir_wav("Choisir le son du mode frequence")
        if not chemin:
            return
        try:
            with wave.open(chemin, "rb") as f:
                valide = f.getsampwidth() == 2 and f.getnframes() > 0
        except (wave.Error, EOFError, OSError):
            valide = False
        if not valide:
            self.info_freq = "Il faut un wav 16 bits"
            return
        self.son_freq = chemin
        self.info_freq = "Son : " + os.path.basename(chemin)
        if not self.instrument.mode:
            self.instrument.charger_son(chemin)

    def enregistrer_son(self):
        """F7 : decompte avec des bips, puis le micro enregistre un son pour le mode frequence"""
        if micro.trouver_micro() is None:
            self.info_freq = "Aucun micro branche"
            return
        self.couper_son()
        # pas d'effets et sine.wav pendant les bips
        self.instrument.niveau_reverb = 0
        self.instrument.niveau_chorus = 0
        self.instrument.charger_son(WAVEFORM_PATH)
        for n in [3, 2, 1]:
            self.afficher_message(str(n))
            micro.bip(self.instrument)
            time.sleep(0.8)
        self.afficher_message("Enregistrement... fais un son !")
        try:
            chemin = micro.enregistrer()
            if chemin is None:
                self.info_freq = "Rien entendu ou son trop court"
            else:
                self.son_freq = chemin
                self.info_freq = "Son : " + os.path.basename(chemin)
        except sd.PortAudioError:
            self.info_freq = "Erreur avec le micro"
        pygame.event.clear(pygame.MOUSEBUTTONDOWN) # on oublie les clics faits pendant l'enregistrement
        self.change_mode(self.instrument.mode) # recharge le bon son

    def afficher_message(self, message):
        """Affiche un message seul au milieu de l'ecran"""
        settings.screen.fill(settings.grey)
        texte = self.font.render(message, True, "black")
        settings.screen.blit(texte, texte.get_rect(center=(settings.s_width // 2, settings.s_height // 2)))
        pygame.display.flip()
        pygame.event.pump() # pour que la fenetre ne se bloque pas
