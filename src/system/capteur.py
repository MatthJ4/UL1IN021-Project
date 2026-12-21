import RPi.GPIO as GPIO
from grove.grove_ultrasonic_ranger import GroveUltrasonicRanger
from grove.grove_button import GroveButton
from grove.adc import ADC
import numpy as np
import sounddevice as sd
import time
from src.system.effets import Reverb, Chorus, TAILLE_BLOC, FREQ_ECH

FREQ_MIN = 261.625565 #Hz (C4 in universal writing)
DIST_MAX = 48 #cm
LARG_NOTE = 2
DELAY = 0.01 #seconds
NB_NOTES = 24
B_DELAY = 2 #seconds
AUDIO_DEVICE = 1 #meme sortie son que dans mode_freq.py
VOLUME = 0.5
POT_REVERB = 4 #port A4
POT_CHORUS = 6 #port A6

def trouver_adc():
    """Cherche l'ADC du Grove Base Hat (adresse 0x04 ou 0x08 selon la version du hat).
    Renvoie None si on le trouve pas : dans ce cas on joue sans effets au lieu de planter."""
    for adresse in [0x04, 0x08]:
        adc = ADC(adresse)
        try:
            adc.read(0)
            print("ADC trouve a l'adresse", hex(adresse))
            return adc
        except SystemExit: # grove fait sys.exit(2) quand le hat repond pas en I2C
            pass
    print("ADC pas trouve -> potentiometres ignores, pas d'effets (verifier que l'I2C est active)")
    return None

class Instrument:
    """Capteur de distance + haut parleurs"""

    def __init__(self):
        GPIO.setmode(GPIO.BCM)
        self.ultrasonic = GroveUltrasonicRanger(5)
        self.odown = GroveButton(24)
        self.oup = GroveButton(26)
        self.distance = DIST_MAX #only for init
        self.note_pot = None
        self.note = None
        self.depuis = 0.0
        self.mode = False
        self.octave_change_time = 0.0

        # son : on fabrique un sinus avec numpy au lieu du PWM, pour pouvoir ajouter des effets
        self.freq = FREQ_MIN
        self.playing = False
        self.phase = 0.0
        self.adc = trouver_adc()
        self.pot_reverb = 0.0
        self.pot_chorus = 0.0
        self.reverb = Reverb()
        self.chorus = Chorus()
        self.stream = sd.OutputStream(samplerate=FREQ_ECH, channels=1, device=AUDIO_DEVICE, blocksize=TAILLE_BLOC, callback=self.play_audio)
        self.stream.start()

    def play_audio(self, outdata, frames, time_info, status):
        """Fonction appelee par sounddevice a chaque fois qu'il faut un nouveau bloc de son"""
        if self.playing:
            t = self.phase + 2 * np.pi * self.freq * np.arange(frames) / FREQ_ECH
            son = VOLUME * np.sin(t)
            self.phase = (self.phase + 2 * np.pi * self.freq * frames / FREQ_ECH) % (2 * np.pi)
        else:
            son = np.zeros(frames, dtype=np.float32) # silence, mais la reverb continue de sonner
        son = self.chorus.process(son, self.pot_chorus)
        son = self.reverb.process(son, self.pot_reverb)
        outdata[:, 0] = np.clip(son, -1, 1)

    def update(self):
        """Update for the instrument"""
        # lecture des potentiometres (adc.read donne une valeur entre 0 et 1000)
        if self.adc is not None:
            self.pot_reverb = self.adc.read(POT_REVERB) / 1000
            self.pot_chorus = self.adc.read(POT_CHORUS) / 1000

        dist_brut = self.ultrasonic.get_distance()
        self.distance = 0.8 * self.distance + 0.2 * dist_brut #lissage
        if time.monotonic() - self.octave_change_time >= B_DELAY:
            self.oup.on_press = self.up_octave()
            self.odown.on_press = self.down_octave()
        if self.distance > DIST_MAX:
                self.note_pot = None
                self.playing = False
                self.note = None
                return
        if self.mode:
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
        else:
            ratio = DIST_MAX / self.distance
            self.playing = True
            self.freq = FREQ_MIN * ratio

    def close(self):
        self.stream.stop()
        self.stream.close()
        GPIO.cleanup()

    def up_octave(self):
        global FREQ_MIN
        if FREQ_MIN != 523.25113:
            FREQ_MIN *= 2
            self.octave_change_time = time.monotonic()

    def down_octave(self):
        global FREQ_MIN
        if FREQ_MIN != 16.3515978625:
            FREQ_MIN = FREQ_MIN/2
            self.octave_change_time = time.monotonic()
