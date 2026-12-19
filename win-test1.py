import sys

import serial

PORT = sys.argv[1] if len(sys.argv) > 1 else "COM3"
RAW_MODE = b"0\n"   # hex 30 0A: asks the gateway for RAW mode

ser = serial.Serial(PORT, baudrate=115200, timeout=1.0)
try:
    ser.dtr = True        # tell the gateway an application is connected
    ser.write(RAW_MODE)   # must happen within 2 s of opening the port
    for _ in range(20):
        line = ser.readline()   # waits up to 1 s for a full line
        print(repr(line))
finally:
    ser.dtr = False
    ser.close()
