import sys
import time
from collections import Counter

from gateway import LineReader, close_gateway, find_ydnu_port, open_gateway
from rawline import parse_line

port = sys.argv[1] if len(sys.argv) > 1 else find_ydnu_port()
if port is None:
    sys.exit("No YDNU-02 found. Pass the COM port name as an argument.")

ser = open_gateway(port)
reader = LineReader(ser)
counts, ignored = Counter(), 0
end = time.monotonic() + 10
print(f"Listening on {port} for 10 seconds...")
try:
    while time.monotonic() < end:
        for text in reader.read_lines():
            frame = parse_line(text)
            if frame is None:
                ignored += 1
            else:
                counts[frame.can_id] += 1
finally:
    close_gateway(ser)

print(f"{sum(counts.values())} valid lines, {ignored} ignored, {len(counts)} distinct CAN IDs")
for can_id, n in counts.most_common(10):
    print(f"  {can_id:08X}  {n:5d} frames")
