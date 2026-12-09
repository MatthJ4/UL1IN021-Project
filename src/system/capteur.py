import RPi.GPIO as GPIO
from grove.grove_ultrasonic_ranger import GroveUltrasonicRanger
from grove.grove_button import GroveButton
import time

SPEAKER = 12
FREQ_MIN = 261.625565 #Hz (C4 in universal writing)
DIST_MAX = 48 #cm
LARG_NOTE = 2
DELAY = 0.01 #seconds
NB_NOTES = 24
B_DELAY = 2 #seconds

class Instrument:
    """Capteur de distance + haut parleurs"""

    def __init__(self):
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(SPEAKER, GPIO.OUT)
        self.ultrasonic = GroveUltrasonicRanger(5)
        self.odown = GroveButton(24)
        self.oup = GroveButton(26)
        self.pwm = GPIO.PWM(SPEAKER, 500)
        self.pwm.start(0)
        self.distance = DIST_MAX #only for init
        self.note_pot = None
        self.note = None
        self.depuis = 0.0
        self.mode = False
        self.octave_change_time = 0.0

    def update(self):
        """Update for the instrument"""
        dist_brut = self.ultrasonic.get_distance()
        self.distance = 0.8 * self.distance + 0.2 * dist_brut #lissage
        if time.monotonic() - self.octave_change_time >= B_DELAY:
            self.oup.on_press = self.up_octave()
            self.odown.on_press = self.down_octave()
        if self.distance > DIST_MAX:
                self.note_pot = None
                self.pwm.ChangeDutyCycle(0)
                self.note = None
                return
        if self.mode:
            temps = time.monotonic()
            
            note = min(int(self.distance // LARG_NOTE), NB_NOTES - 1)
            if self.distance <= DIST_MAX and self.note is None:
                self.pwm.ChangeDutyCycle(50)
            if note == self.note:
                self.note_pot = None
            elif note != self.note_pot:
                self.note_pot = note
                self.depuis = temps
            elif temps - self.depuis >= DELAY:
                self.note_pot = None
                self.note = note
                self.pwm.ChangeFrequency(FREQ_MIN * 2 ** (note / 12))
        else:
            ratio = DIST_MAX / self.distance
            self.pwm.ChangeDutyCycle(50)
            self.pwm.ChangeFrequency(FREQ_MIN * ratio)

    def close(self):
        self.pwm.stop()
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
            



























        



