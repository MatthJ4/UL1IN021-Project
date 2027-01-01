import RPi.GPIO as GPIO
from grove.grove_ultrasonic_ranger import GroveUltrasonicRanger
from grove.grove_button import GroveButton
import numpy as np
import sounddevice as sd
import time
import wave
from pathlib import Path
from src.system.effets import Reverb, Chorus, TAILLE_BLOC, FREQ_ECH



def trouver_sortie():
    """ CHerche la pise jack du Raspberry, sinon None = sortie default"""
    for i, appareil in enumerate(sd.query_devices()):
        if "Headphones" in appareil["name"] and appareil["max_output_channels"] > 0:
            return i
    return None
    
#constante/def capteur.py
AUDIO_DEVICE = trouver_sortie()
FREQ_MIN = 261.625565 #Hz (C4 in universal writing)
DIST_MAX = 48 #cm
LARG_NOTE = 2
DELAY = 0.01 #seconds
NB_NOTES = 24
B_DELAY = 0.3 #seconds
WAVEFORM_PATH = Path(__file__).with_name("sine.wav")
VOLUME = 0.5 #1 max
DIST_FREQ = 40 #cm
DIST_VOL = 40 #cm
FREQ_HAUTE = 880 #hz, octave de depart
FREQ_NORMALE = 440 #hz, un enregistrement est joue a sa vitesse normale a cette frequence (main a 20 cm)
TAILLE_ONDE = 5000 #samples, un fichier plus long est un enregistrement et pas une onde comme sine.wav
DIC_OCTAVE = {
    -2: 1/4,
    -1: 1/2,
     0: 1,
     1: 2,
     2: 4
}

class Instrument:
    """Capteur de distance + haut parleurs"""

    def __init__(self):
        GPIO.setmode(GPIO.BCM)
        self.ultrasonic = GroveUltrasonicRanger(5)
        self.ultrasonic_vol = GroveUltrasonicRanger(16)
        self.o_down = GroveButton(24)
        self.o_up = GroveButton(26)
        #Altenative bouton octave :
        self.octave = 0
        self.octave_change_time = 0.0
        self.o_up.on_press = lambda *args: self.up_octave()
        self.o_down.on_press = lambda*args: self.down_octave()
        #
        self.distance = DIST_MAX #only for init
        self.dist_vol = DIST_VOL
        self.volume = VOLUME
        
        self.note_pot = None
        self.note = None
        self.depuis = 0.0
        self.mode = False
        self.octave_change_time = 0.0
        

        # son : on fabrique un sinus avec numpy au lieu du PWM, pour pouvoir ajouter des effets
        self.freq = FREQ_MIN
        self.playing = False
        self.phase = 0.0
        
        #Pour le sample du mode freq :
        self.position = 0.0
        self.charger_son(WAVEFORM_PATH)
        
        # niveau des effets entre 0 et 1, regle par les curseurs de l'interface (app.py)
        self.niveau_reverb = 0.0
        self.niveau_chorus = 0.0
        self.reverb = Reverb()
        self.chorus = Chorus()
        self.stream = sd.OutputStream(samplerate=FREQ_ECH, channels=1, device=AUDIO_DEVICE, blocksize=TAILLE_BLOC, callback=self.play_audio)
        self.stream.start()
    
    def charger_son(self, chemin):
        with wave.open(str(chemin), "rb") as f:
            canaux = f.getnchannels()
            freq_fichier = f.getframerate()
            brut = f.readframes(f.getnframes())
        s = np.frombuffer(brut, dtype="<i2").astype(np.float32) / 32768
        
        if canaux > 1: # On met en mono si le son est stereo
            s = s.reshape(-1, canaux).mean(axis=1)
        
        # vitesse = de combien on avance dans le son a chaque sample, pour 1 Hz
        if len(s) > TAILLE_ONDE: # enregistrement : la main change la vitesse de lecture
            self.vitesse = freq_fichier / FREQ_ECH / FREQ_NORMALE
        else: # une seule periode (comme sine.wav) : on la repete freq fois par seconde
            self.vitesse = len(s) / FREQ_ECH
        self.samples = np.append(s, s[0])
    
    def play_audio(self, outdata, frames, time_info, status):
        """Fonction appelee par sounddevice a chaque fois qu'il faut un nouveau bloc de son"""
        if self.playing:
            s = self.samples
            n = len(s) - 1
            pas = self.freq * DIC_OCTAVE[self.octave] * self.vitesse
            positions = (self.position + np.arange(frames) * pas) % n
            # entre 2 samples on fait la moyenne (plus rapide que np.interp quand le son est long)
            i = positions.astype(int)
            reste = positions - i
            son = self.volume * ((1 - reste) * s[i] + reste * s[i + 1])
            self.position = (self.position + frames * pas) % n
        else:
            son = np.zeros(frames, dtype=np.float32) # silence, mais la reverb continue de sonner
        son = self.chorus.process(son, self.niveau_chorus)
        son = self.reverb.process(son, self.niveau_reverb)
        outdata[:, 0] = np.clip(son, -1, 1)

    def update(self):
        """Update for the instrument"""
        dist_brut = self.ultrasonic.get_distance()
        brut_vol = self.ultrasonic_vol.get_distance()
        #Lissage data capteur
        self.distance = 0.8 * self.distance + 0.2 * dist_brut 
        self.dist_vol = min(0.8* self.dist_vol + 0.2 * brut_vol, DIST_VOL)
        self.volume = VOLUME * self.dist_vol / DIST_VOL
        # commentaire car appelle la fct tt les 2s sans attendre appuie bouton
        """ 
        if time.monotonic() - self.octave_change_time >= B_DELAY:
            self.o_up.on_press = self.up_octave()
            self.o_down.on_press = self.down_octave()
        """
        if self.distance > DIST_MAX:
                self.note_pot = None
                self.playing = False
                self.note = None
                return
        if self.mode: #mode pallier
            temps = time.monotonic()

            note = min(int(self.distance // LARG_NOTE), NB_NOTES - 1)
            if self.distance <= DIST_MAX and self.note is None:
                self.playing = True
            if note == self.note:
                self.note_pot = None
            elif note != self.note_pot:
                self.note_pot = note
                self.depuis = temps
            elif temps - self.depuis >= DELAY:
                self.note_pot = None
                self.note = note
                self.freq = FREQ_MIN * 2 ** (note / 12)
        else:     	#mode frequence	
            self.note = None #pour repartir propre sur le mode pallier
            if self.distance > DIST_FREQ:
                self.playing = False
            elif self.distance <= DIST_FREQ - 1:
                self.playing = True
            self.freq = FREQ_HAUTE * (self.distance / DIST_FREQ)

    def close(self):
        self.stream.stop()
        self.stream.close()
        GPIO.cleanup()

    def up_octave(self): #monte d'un octave
        self.changer_octave(1)

    def down_octave(self): #descend d'un octave
        self.changer_octave(-1)
        
    def changer_octave(self, sens):
        nv = self.octave + sens
        mtn = time.monotonic()
        if nv in DIC_OCTAVE and mtn - self.octave_change_time >= B_DELAY:
            self.octave = nv
            self.octave_change_time = mtn
        print("bouton", sens, "octave", self.octave)
