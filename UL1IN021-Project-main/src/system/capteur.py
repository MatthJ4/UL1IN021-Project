import RPi.GPIO as GPIO
from grove.grove_ultrasonic_ranger import GroveUltrasonicRanger
import time

SPEAKER = 12
FREQ_MIN = 261.63 #Hz (DO4)
DIST_MAX = 48 #cm
LARG_NOTE = 2
DELAY = 0.08 #sec
NB_NOTES = 24
ACTIVE_DUTY = 50


class Instrument:
    """Capteur de distance + haut parleurs"""

    def __init__(self,pin_ranger: int = 5,pin_speaker: int = SPEAKER,pwm_freq: int = 500):
        self.pin_speaker = pin_speaker
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(self.pin_speaker, GPIO.OUT)
        self.ultrasonic = GroveUltrasonicRanger(pin_ranger)
        self.pwm = GPIO.PWM(self.pin_speaker, pwm_freq)
        self.pwm.start(0)
        self.distance = 20 #pour l'init seulement
        self.note_pot = None
        self.note = None
        self.depuis = 0.0
        self._freqs = [FREQ_MIN*(2**(i/12))for i in range(NB_NOTES)]

    def update(self):
        """Update de l'instrument toutes les frames"""
        dist_brut = self.ultrasonic.get_distance()
        if dist_brut is None:
            return
        distance_clamped = max(0.0,float(dist_brut))
        self.distance = 0.8* self.distance+0.2*distance_clamped #lissage
        maintenant = time.monotonic()
        if self.distance > DIST_MAX:
            self._silence()
            return
        maintenant = time.monotonic()
        candidate = min(int(self.distance//LARG_NOTE),NB_NOTES -1)
        
        if candidate == self.note:
            self.note_pot = None
            return
        
        if candidate != self.note_pot:
            self.note_pot = candidate
            self.depuis = maintenant
            return
        if maintenant - self.depuis >= DELAY:
            self._activer_note(candidate)
    
    def _silence(self):
        if self.note is not None:
            self.pwm.ChangeDutyCycle(0)
            self.note = None
        self.note_pot = None
    
    def _activer_note(self,note:int):
        freq = self._freqs[note]
        if self.note is None:
            self.pwm.ChangeFrequency(freq)
            self.pwm.ChangeDutyCycle(ACTIVE_DUTY)
        elif note!= self.note:
            self.pwm.ChangeFrequency(freq)
        self.note = note
        self.note_pot = None
        
            

    def close(self):
        self.pwm.stop()
        GPIO.cleanup()


























        



