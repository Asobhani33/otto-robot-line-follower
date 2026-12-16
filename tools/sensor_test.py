"""
Sensor test for the HP Otto line sensors.

The robot's eyes show what each line sensor sees:
  green  = white
  yellow = grey (finish area)
  red    = black (line)
The raw values are also printed to the monitor.
"""
from machine import Pin, ADC
from time import sleep
from ottoneopixel import OttoUltrasonic

ultrasonic = OttoUltrasonic(18, 19)   # Connector 1: eye lights + distance
analogL = ADC(Pin(32))                # Connector 6: left line sensor
analogR = ADC(Pin(33))                # Connector 7: right line sensor

GREY_MIN = 185    # above this = grey
LINE = 800        # above this = black

def color_for(value):
    """Return an eye colour for one sensor value."""
    if value > LINE:
        return "fe0000"      # red = black
    elif value > GREY_MIN:
        return "ffff00"      # yellow = grey
    else:
        return "00ff00"      # green = white

while True:
    left = analogL.read()
    right = analogR.read()
    ultrasonic.ultrasonicRGB1(color_for(left), color_for(right))
    print("Left: " + str(left) + "   Right: " + str(right))
    sleep(0.3)
