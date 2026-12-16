# Otto Robot – Line Follower (MicroPython)

A line-following program for the **HP Otto Starter Kit** robot (ESP32, MicroPython), made as a school project at **Taitotalo** (Software Developer studies, Group 2), November–December 2026.

The robot:

1. shows a **countdown** with red, yellow and green lights and a beep,
2. **follows a black line** with two infrared line sensors,
3. **stops when a hand is in front** of it (ultrasonic sensor, 10 cm) and continues when the hand is removed,
4. **stops on the grey finish area**, plays a happy sound and shows a smiley face on the LED ring.

## Hardware

- HP Otto Starter Kit (ESP32 with MicroPython)
- 2 servo motors (wheels)
- 2 infrared line sensors (ADC pins 32 and 33)
- Ultrasonic distance sensor with eye LEDs
- 13-LED ring and buzzer

## Project structure

```
src/otto_line_follower.py   final competition program
tools/sensor_test.py        shows what each line sensor sees (eye colours + values)
tools/calibrate.py          measures white, grey and black and prints thresholds
docs/Ryhma2_dokumentaatio.docx   team project documentation (in Finnish)
```

## How it works

The main loop reads both line sensors once and does **only one thing** per loop:

```
countdown
while True:
    read sensors
    if both sensors on grey  -> stop at the finish
    elif hand in front       -> stop and show red lights
    else                     -> follow the line
```

The loop is inside `try / except / finally`, so the motors always stop when the program ends.

### Thresholds (measured)

| Surface | Sensor value (0–4095) |
|---|---|
| White | about 95–120 |
| Grey (finish) | 185–1000 |
| Black (line) | over 800 (measured 1500–4095) |

### Line following

Servo value **77 = wheel stopped**. The motors are mirrored: the left wheel goes forward above 77, the right wheel below 77. The left motor is a little faster, so the values are not symmetric.

| Situation | Left | Right | Action |
|---|---|---|---|
| Both sensors black (junction) | 100 | 82 | turn right |
| Right sensor black | 100 | 82 | turn right |
| Left sensor black | 77 | 60 | turn left |
| Both white | 85 | 68 | straight |

The **right sensor is checked first**: at the junction in the competition map's circle both sensors see black, and the exit is on the right. Checking the left sensor first made the robot drive around the circle forever.

## Running it

1. Install mpremote on your computer: `pip install mpremote`
2. Connect the robot with a USB cable and find its COM port.
3. Upload the program as `main.py` so it starts without a cable:

```
python -m mpremote connect COM5 cp src/otto_line_follower.py :main.py
python -m mpremote connect COM5 reset
```

The program uses the HP Otto libraries (`ottomotor`, `ottobuzzer`, `ottoneopixel`), which are built into the robot's firmware.

## Challenges

- **Old code kept running** – fixed with a new USB cable, mpremote and a version number printed to the monitor.
- **Grey looked almost white** to the sensors – measured the values many times and gave grey its own range.
- **Robot circled the ring** – check the right sensor first.
- **Ultrasonic sensor returned -1** and stopped the robot for no reason – only accept distances above 0.

## Team

Group 2: Márcia Lima, Ali Sobhani, Nguyen Pham Thuc Trinh.
My part: wheel speed tuning and colour thresholds, using VS Code and mpremote.
