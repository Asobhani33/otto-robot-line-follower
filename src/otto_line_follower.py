"""
Otto-robotin kisaohjelma (Ryhmä 2, Taitotalo).

Robotti tekee lähtölaskennan valoilla ja äänillä, seuraa mustaa viivaa
kahdella viiva-anturilla, pysähtyy, kun käsi tai este on edessä,
ja pysähtyy lopuksi vaaleanharmaalle maalialueelle.
"""

# -----------------------------
# Imports (Otto libraries)
# -----------------------------

from time import sleep                  # sleep(seconds): wait
from machine import Pin, ADC            # Pin = connector, ADC = read analog value 0-4095
from ottoneopixel import OttoUltrasonic # ultrasonic sensor + 6 eye lights
from ottobuzzer import OttoBuzzer       # buzzer (sounds)
from ottoneopixel import OttoNeoPixel   # LED ring
from ottomotor import OttoMotor         # two wheel motors (servos)

# -----------------------------
# Initial settings
# -----------------------------

offsetL = 0                           # small fix if the left wheel is faster/slower
offsetR = 0                           # small fix if the right wheel is faster/slower

ultrasonic = OttoUltrasonic(18, 19)   # Connector 1: pin 18 = eye lights, pin 19 = distance
buzzer = OttoBuzzer(25)               # Built in buzzer
analogL = ADC(Pin(32))                # Connector 6: left line sensor
analogR = ADC(Pin(33))                # Connector 7: right line sensor
motor = OttoMotor(13, 14)             # Connectors 10 & 11: wheel motors

bright = 0.8                          # brightness variable for lights
n = 13                                # Number of LEDs in ring
ring = OttoNeoPixel(4, n)             # Connector 5: LED ring

# colours for the LED ring: index 0-d (hex) = one colour
_ring_palette = ['ff0000','ff7f00','ffff00','7fff00','00ff00','00ff7f','00ffff','007fff','0000ff','7f00ff','ff007f','ff00ff','ffffff','000000']
def fill_ring_palette(cells):
    """Näyttää LED-renkaassa värikuvion. Jokainen merkki on yhden valon väri."""
    ring.fillRGBRing(*[_ring_palette[int(c, 16)] for c in cells])   # one character -> one LED colour

# -----------------------------
# Thresholds (measured values)
# -----------------------------
# white: less than 120
# grey (finish line): between 185-1000
# black (line): about 2600-3500 (measured), so 800 is safe for the line

LINE = 800            # above this = black line (for turning)
HAND_CM = 10          # hand closer than this = stop

# -----------------------------
# LED initialization
# -----------------------------

def start_leds():
    """Lähtölaskenta: punainen, keltainen ja vihreä valo, jokaisen kanssa äänimerkki."""
    ultrasonic.ultrasonicRGB1("fe0000", "fe0000")   # red eyes
    buzzer.playNote(392, 125)                       # beep
    sleep(1)

    ultrasonic.ultrasonicRGB1("ffff00", "ffff00")   # yellow eyes
    buzzer.playNote(392, 125)
    sleep(1)

    ultrasonic.ultrasonicRGB1("00ff00", "00ff00")   # green eyes = go
    buzzer.playNote(392, 125)

# -----------------------------
# Read sensor values
# -----------------------------

def read_sensors():
    """Lukee molemmat viiva-anturit kerran ja palauttaa arvot (vasen, oikea)."""
    left = analogL.read()                   # 0-4095, dark surface = big value
    right = analogR.read()
    # print("Left sensor value:", left)     # remove the # to measure again
    # print("Right sensor value:", right)
    return left, right

# -----------------------------
# Finish line (GREY)
# -----------------------------

def is_finish(left, right):
    """Palauttaa True, jos molemmat anturit ovat harmaalla alueella (arvo 185–1000)."""
    return left > 185 and left < 1000 and right > 185 and right < 1000   # both sensors on grey


def finish():
    """Pysäyttää robotin maalissa, soittaa iloisen äänen ja näyttää hymynaaman LED-renkaassa.
    Robotti jää paikalleen, kunnes ohjelma lopetetaan.
    """
    motor.Stop(1)                              # stop the wheels
    ring.cycle(n, int(254 * bright), 0, 0, 150)   # red light runs around the ring
    buzzer.playEmoji("S_happy")                # happy sound
    while True:                      # stay stopped forever
        motor.Stop(1)                # motor keeps the last command, so stop again
        fill_ring_palette("d00dd8d8dd000")     # smiley face on the LED ring
        sleep(1)

# -----------------------------
# Hand in front
# -----------------------------

def hand_in_front():
    """Mittaa etäisyyden ultraäänianturilla. Palauttaa True, jos käsi on enintään HAND_CM:n päässä.
    Arvo -1 (ei kaikua) ei pysäytä robottia.
    """
    dist = ultrasonic.readultrasonicRGB(1)    # measure only once
    return dist > 0 and dist <= HAND_CM       # > 0: ignore -1 (no echo)


def stop_for_hand():
    """Pysäyttää robotin, kun käsi on edessä: punaiset valot ja äänimerkki."""
    ring.fillAllRGBRing("fe0000")                   # red LED ring
    ultrasonic.ultrasonicRGB1("fe0000", "fe0000")   # red eyes
    buzzer.playNote(392, 125)                       # beep
    motor.Stop(1)                                   # stop the wheels

# -----------------------------
# Line following
# -----------------------------

def follow_line(left, right):
    """Seuraa mustaa viivaa.

    Oikea anturi tarkistetaan ensin. Risteyksessä molemmat anturit näkevät mustaa,
    ja robotti kääntyy oikealle, jotta se pääsee ulos ympyrästä.
    Molemmat valkoisella -> robotti ajaa suoraan.
    """
    # duty 77 = wheel stops. Motors are mirrored: left forward > 77, right forward < 77.

    if left > LINE and right > LINE:                # BOTH black (big junction) -> prefer RIGHT
        ultrasonic.ultrasonicRGB1("00ff00", "fe0000")   # right eye red = turning right
        motor.leftServo.duty(100 + offsetL)   # left wheel fast
        motor.rightServo.duty(82 + offsetR)   # right wheel (inner) slow
        #print('prefer right')                      # for testing
            
    elif right > LINE:                                # line on the right -> turn right
        ultrasonic.ultrasonicRGB1("00ff00", "fe0000")   # right eye red = turning right
        motor.leftServo.duty(100 + offsetL)  # left wheel fast
        motor.rightServo.duty(82 + offsetR)  # right wheel (inner) slow
        #print('right')                             # for testing
        
    elif left > LINE:                                   # line on the left -> turn left
        ultrasonic.ultrasonicRGB1("fe0000", "00ff00")   # left eye red = turning left
        motor.leftServo.duty(77 + offsetL)    # left wheel (inner) stops
        motor.rightServo.duty(60 + offsetR)   # right wheel forward
        #print('left')                               # for testing

    else:                                             # both white (or grey) -> straight
        ultrasonic.ultrasonicRGB1("00ff00", "00ff00")   # both eyes green
        ring.fillAllRGBRing("33ff33")                   # green LED ring
        motor.leftServo.duty(85 + offsetL)    # both wheels forward
        motor.rightServo.duty(68 + offsetR)
        #print("V: 107")                            # to know which version Otto is running
       

# -----------------------------
# Main program
# -----------------------------

start_leds()                              # countdown: red, yellow, green

try:
    while True:                           # repeat forever, no sleep -> read sensors all the time
        left, right = read_sensors()      # 1. read the line sensors once
    
        if is_finish(left, right):        # 2. grey finish line? -> stop forever
            finish()
        elif hand_in_front():             # 3. hand in front? -> stop
            stop_for_hand()
        else:                             # 4. otherwise -> follow the line
            follow_line(left, right)
except Exception as e:
    print('Virheellinen!', e)             # show the real error
finally:
    motor.Stop(1)                         # always stop the wheels when the program ends
