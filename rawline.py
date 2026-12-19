"""Parse lines in the Yacht Devices RAW format. No PGN decoding happens here."""
import re
from dataclasses import dataclass
from typing import Optional

RAW_LINE = re.compile(
    r"^(?P<time>\d{2}:\d{2}:\d{2}\.\d{3}) "
    r"(?P<direction>[RT]) "
    r"(?P<can_id>[0-9A-Fa-f]{1,8}) "
    r"(?P<data>[0-9A-Fa-f]{2}(?: [0-9A-Fa-f]{2}){0,7})$"
)


@dataclass(frozen=True)
class RawFrame:
    device_time: str   # "hh:mm:ss.ddd", time of day only
    direction: str     # "R" or "T"
    can_id: int        # 29-bit identifier
    data: bytes        # 1 to 8 bytes


def parse_line(text: str) -> Optional[RawFrame]:
    """Return a RawFrame, or None if the text is not a valid RAW line."""
    match = RAW_LINE.match(text.strip())
    if match is None:
        return None
    return RawFrame(
        device_time=match["time"],
        direction=match["direction"],
        can_id=int(match["can_id"], 16),
        data=bytes.fromhex(match["data"]),
    )


if __name__ == "__main__":
    frame = parse_line("17:33:21.141 R 09F80115 A0 7D E6 18 C0 05 FB D5")
    assert frame == RawFrame("17:33:21.141", "R", 0x09F80115, bytes.fromhex("A07DE618C005FBD5"))
    assert parse_line("17:33:21.108 R 19F51323 02 00").data == b"\x02\x00"
    assert parse_line("$--GGA,173412.00,4146.5882,N,07029.6988,W,2*7F") is None   # NMEA 0183
    assert parse_line("17:33:21.141 R 09F80115 A0 7D E6 18 C0 05 FB D5 00") is None  # 9 bytes
    assert parse_line("17:33:21.1") is None                                           # cut off
    assert parse_line("") is None
    print("rawline.py self-test passed")
