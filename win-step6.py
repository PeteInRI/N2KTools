import sys
import time

from gateway import LineReader, close_gateway, find_ydnu_port, open_gateway
from rawline import parse_line
from rotator import RotatingWriter

FILE_SECONDS = 10.0
RUN_SECONDS = 35.0

port = sys.argv[1] if len(sys.argv) > 1 else find_ydnu_port()
if port is None:
    sys.exit("No YDNU-02 found. Pass the COM port name as an argument.")

writer = RotatingWriter("recordings", FILE_SECONDS, prefix="step6")
ser = open_gateway(port)
reader = LineReader(ser)
start = time.monotonic()
writer.open_new(start)
print(f"Recording for {RUN_SECONDS:.0f} s in {FILE_SECONDS:.0f} s files...")
try:
    while time.monotonic() - start < RUN_SECONDS:
        for text in reader.read_lines():
            if parse_line(text) is not None:
                writer.write(text)
        now = time.monotonic()
        if writer.due(now):
            finished, count = writer.path.name, writer.count
            writer.roll(now)
            print(f"  closed {finished}: {count} messages")
finally:
    writer.close()
    close_gateway(ser)

print(f"Done. {writer.files_closed} files, {writer.total} messages in total.")
