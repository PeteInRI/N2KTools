"""Helpers for talking to a Yacht Devices YDNU-02 in RAW mode."""
from typing import List, Optional

import serial
from serial.tools import list_ports

YDNU_VID, YDNU_PID = 0x0483, 0xA217   # USB IDs listed in the YDNU-02 manual
RAW_MODE = b"0\n"                      # hex 30 0A, activates RAW mode


def find_ydnu_port() -> Optional[str]:
    """Return the COM port of the first YDNU-02 found, or None."""
    for port in list_ports.comports():
        if port.vid == YDNU_VID and port.pid == YDNU_PID:
            return port.device
    return None


def open_gateway(port: str) -> serial.Serial:
    """Open the port, raise DTR and request RAW mode."""
    ser = serial.Serial(port, baudrate=115200, timeout=0.1)
    try:
        ser.dtr = True
        ser.write(RAW_MODE)
    except Exception:
        ser.close()
        raise
    return ser


def close_gateway(ser: serial.Serial) -> None:
    try:
        ser.dtr = False
    except serial.SerialException:
        pass   # the cable may already be unplugged
    ser.close()


class LineReader:
    """Turns the serial byte stream into complete text lines."""

    MAX_PENDING = 4096   # discard junk that never ends with a line feed

    def __init__(self, ser: serial.Serial):
        self.ser = ser
        self.buffer = bytearray()

    def read_lines(self) -> List[str]:
        """Wait up to the port timeout for data, then return all complete lines."""
        chunk = self.ser.read(max(1, self.ser.in_waiting))
        if chunk:
            self.buffer.extend(chunk)
        lines = []
        while True:
            end = self.buffer.find(b"\n")
            if end < 0:
                break
            raw = bytes(self.buffer[:end])
            del self.buffer[: end + 1]
            text = raw.decode("ascii", errors="replace").strip()
            if text:
                lines.append(text)
        if len(self.buffer) > self.MAX_PENDING:
            self.buffer.clear()
        return lines
