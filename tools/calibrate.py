from machine import Pin, ADC
from time import sleep
from ottoneopixel import OttoUltrasonic
from ottobuzzer import OttoBuzzer

ultrasonic = OttoUltrasonic(18, 19)   # Connector 1
buzzer = OttoBuzzer(25)               # Built in buzzer
analogL = ADC(Pin(32))                # Connector 6
analogR = ADC(Pin(33))                # Connector 7

HAND_CM = 10

# Surfaces to measure, in this order. Eye colour shows which one is next.
SURFACES = [
    ("WHITE",      "00ff00"),   # green
    ("LIGHT GREY", "0000ff"),   # blue   (finish area)
    ("DARK GREY",  "ffff00"),   # yellow (stop 3 s line)
    ("BLACK",      "fe0000"),   # red    (line to follow)
]

def hand_in_front():
    dist = ultrasonic.readultrasonicRGB(1)
    return dist > 0 and dist <= HAND_CM

def wait_for_hand():
    while not hand_in_front():
        sleep(0.1)

def wait_hand_gone():
    while hand_in_front():
        sleep(0.1)

def measure(color):
    # 20 readings in about 1 second, return the average
    totalL = 0
    totalR = 0
    for i in range(20):
        totalL = totalL + analogL.read()
        totalR = totalR + analogR.read()
        sleep(0.05)
    return totalL // 20, totalR // 20

results = {}

print("=== CALIBRATION ===")
for name, color in SURFACES:
    ultrasonic.ultrasonicRGB1(color, color)
    print("Put BOTH sensors on " + name + ", then hold your hand in front of the eyes.")
    wait_for_hand()
    buzzer.playNote(392, 125)
    print("Measuring " + name + " ... keep the robot still")
    sleep(1)                                  # time to take the hand away
    left, right = measure(color)
    results[name] = (left, right)
    print(name + ":  Left " + str(left) + "   Right " + str(right))
    buzzer.playNote(523, 125)
    wait_hand_gone()
    sleep(0.5)

wL, wR = results["WHITE"]
lL, lR = results["LIGHT GREY"]
dL, dR = results["DARK GREY"]
bL, bR = results["BLACK"]

print("")
print("=== RESULTS ===")
print("WHITE       Left " + str(wL) + "   Right " + str(wR))
print("LIGHT GREY  Left " + str(lL) + "   Right " + str(lR))
print("DARK GREY   Left " + str(dL) + "   Right " + str(dR))
print("BLACK       Left " + str(bL) + "   Right " + str(bR))

ok = True
if not (wL < lL < dL < bL):
    print("WARNING: LEFT sensor colours are not in order white < light < dark < black")
    ok = False
if not (wR < lR < dR < bR):
    print("WARNING: RIGHT sensor colours are not in order white < light < dark < black")
    ok = False

print("")
print("=== COPY THESE LINES INTO ottov5.py ===")
print("LIGHT_MIN_L = " + str((wL + lL) // 2))
print("LIGHT_MIN_R = " + str((wR + lR) // 2))
print("DARK_MIN_L  = " + str((lL + dL) // 2))
print("DARK_MIN_R  = " + str((lR + dR) // 2))
print("BLACK_MIN_L = " + str((dL + bL) // 2))
print("BLACK_MIN_R = " + str((dR + bR) // 2))

if ok:
    ultrasonic.ultrasonicRGB1("00ff00", "00ff00")
    buzzer.playEmoji("S_happy")
else:
    ultrasonic.ultrasonicRGB1("fe0000", "fe0000")
    print("Check the warnings above and send the results to Claude.")

while True:
    sleep(1)
