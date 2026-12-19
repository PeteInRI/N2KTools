"""Minimal NMEA 2000 helpers: CAN ID <-> (priority, PGN, source, destination)."""
from dataclasses import dataclass

BROADCAST = 255


@dataclass(frozen=True)
class N2kId:
    priority: int
    pgn: int
    source: int
    destination: int  # 255 = broadcast


def decode_id(can_id: int) -> N2kId:
    source = can_id & 0xFF
    ps = (can_id >> 8) & 0xFF
    pf = (can_id >> 16) & 0xFF
    dp = (can_id >> 24) & 0x01
    priority = (can_id >> 26) & 0x07
    if pf < 240:  # PDU1: addressed, PS is the destination
        return N2kId(priority, (dp << 16) | (pf << 8), source, ps)
    return N2kId(priority, (dp << 16) | (pf << 8) | ps, source, BROADCAST)


def encode_id(priority: int, pgn: int, source: int, destination: int = BROADCAST) -> int:
    dp = (pgn >> 16) & 0x01
    pf = (pgn >> 8) & 0xFF
    ps = destination if pf < 240 else pgn & 0xFF
    return (priority << 26) | (dp << 24) | (pf << 16) | (ps << 8) | source


if __name__ == "__main__":
    # Self-test using the worked example from the tutorial.
    cid = encode_id(priority=2, pgn=130306, source=0x23)
    assert cid == 0x09FD0223, hex(cid)
    assert decode_id(cid) == N2kId(2, 130306, 0x23, BROADCAST)
    # An addressed PGN: ISO Request (59904) to device 0x10 from 0x23.
    cid = encode_id(6, 59904, 0x23, destination=0x10)
    assert decode_id(cid) == N2kId(6, 59904, 0x23, 0x10)
    print("n2k.py self-test passed")