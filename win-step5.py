import sys
import time
from pathlib import Path

from gateway import LineReader, close_gateway, find_ydnu_port, open_gateway
from rawline import parse_line

DURATION = 10.0   # seconds

port = sys.argv[1] if len(sys.argv) > 1 else find_ydnu_port()
if port is None:
    sys.exit("No YDNU-02 found. Pass the COM port name as an argument.")

outdir = Path("recordings")
outdir.mkdir(exist_ok=True)
path = outdir / "step5_test.txt"

ser = open_gateway(port)
reader = LineReader(ser)
written = ignored = 0
print(f"Recording {DURATION:.0f} s from {port} to {path} ...")
try:
    with open(path, "w", encoding="ascii", newline="\n") as out:
        deadline = time.monotonic() + DURATION
        while time.monotonic() < deadline:
            for text in reader.read_lines():
                if parse_line(text) is None:
                    ignored += 1
                    continue
                out.write(text + "\n")
                written += 1
finally:
    close_gateway(ser)

print(f"Done. {written} messages written, {ignored} lines ignored.")
