"""Decoders for a few PGNs. Each takes the payload bytes and returns a dict."""
import math
import struct

MS_TO_KNOTS = 1.943844
WIND_REF = {0: "True (north)", 1: "Magnetic", 2: "Apparent", 3: "True (boat)", 4: "True (water)"}
HEADING_REF = {0: "True", 1: "Magnetic"}


def _unsigned(raw: int, scale: float):
    return None if raw >= 0xFFFE else raw * scale


def _signed(raw: int, scale: float):
    return None if raw >= 0x7FFE else raw * scale


def _deg(radians):
    return None if radians is None else round(math.degrees(radians), 1)


def decode_wind(data: bytes) -> dict:
    sid, speed, angle, ref = struct.unpack_from("<BHHB", data)
    speed_ms = _unsigned(speed, 0.01)
    return {
        "sid": None if sid == 0xFF else sid,
        "speed_kn": None if speed_ms is None else round(speed_ms * MS_TO_KNOTS, 1),
        "angle_deg": _deg(_unsigned(angle, 0.0001)),
        "reference": WIND_REF.get(ref & 0x07, "Unknown"),
    }


def decode_heading(data: bytes) -> dict:
    sid, heading, deviation, variation, ref = struct.unpack_from("<BHhhB", data)
    return {
        "sid": None if sid == 0xFF else sid,
        "heading_deg": _deg(_unsigned(heading, 0.0001)),
        "deviation_deg": _deg(_signed(deviation, 0.0001)),
        "variation_deg": _deg(_signed(variation, 0.0001)),
        "reference": HEADING_REF.get(ref & 0x03, "Unknown"),
    }


DECODERS = {
    130306: decode_wind,
    127250: decode_heading,
}