"""Record NMEA 2000 RAW messages from a Yacht Devices YDNU-02 into rotating text files."""
import argparse
import math
import sys
import time

import serial
from rich.live import Live
from rich.panel import Panel
from rich.progress_bar import ProgressBar
from rich.table import Table

from gateway import LineReader, close_gateway, find_ydnu_port, open_gateway
from rawline import parse_line
from rotator import RotatingWriter


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", help="COM port such as COM3 (default: find the YDNU-02 automatically)")
    parser.add_argument("--duration", type=float, default=60.0,
                        help="seconds per file (default 60)")
    parser.add_argument("--files", type=int, default=0,
                        help="stop after this many files (default 0 = run until Ctrl+C)")
    parser.add_argument("--outdir", default="recordings", help="folder for the recordings")
    args = parser.parse_args()
    if args.duration < 1:
        parser.error("--duration must be at least 1 second")
    return args


def render(port: str, writer: RotatingWriter, ignored: int, started: float,
           now: float, files_limit: int) -> Panel:
    remaining = max(0.0, writer.deadline - now)
    seconds_left = math.ceil(remaining)
    elapsed = writer.duration - remaining
    files = str(writer.files_closed) + (f" of {files_limit}" if files_limit else "")

    grid = Table.grid(padding=(0, 2))
    grid.add_column(style="bold cyan")
    grid.add_column()
    grid.add_row("Gateway", port)
    grid.add_row("Current file", writer.path.name + ".part")
    grid.add_row("Messages in file", f"{writer.count:,}")
    grid.add_row("Time remaining", f"{seconds_left // 60:02d}:{seconds_left % 60:02d}")
    grid.add_row("File progress", ProgressBar(total=writer.duration, completed=elapsed, width=30))
    grid.add_row("Files completed", files)
    grid.add_row("Total messages", f"{writer.total:,}")
    grid.add_row("Average rate", f"{writer.total / max(now - started, 0.001):,.0f} msg/s")
    grid.add_row("Ignored lines", f"{ignored:,}")
    grid.add_row("Output folder", str(writer.outdir.resolve()))
    return Panel(grid, title="NMEA 2000 recorder (Ctrl+C to stop)", expand=False)


def main() -> int:
    args = parse_args()
    port = args.port or find_ydnu_port()
    if port is None:
        print("No YDNU-02 gateway found. Check the USB cable, or pass --port COMx.",
              file=sys.stderr)
        return 1
    try:
        ser = open_gateway(port)
    except serial.SerialException as exc:
        print(f"Could not open {port}: {exc}\nIs another program using the gateway?",
              file=sys.stderr)
        return 1

    reader = LineReader(ser)
    writer = RotatingWriter(args.outdir, args.duration)
    ignored = 0
    status = 0
    started = time.monotonic()
    writer.open_new(started)
    try:
        with Live(render(port, writer, ignored, started, started, args.files),
                  refresh_per_second=4) as live:
            while True:
                for text in reader.read_lines():
                    if parse_line(text) is None:
                        ignored += 1
                    else:
                        writer.write(text)
                now = time.monotonic()
                if writer.due(now):
                    if args.files and writer.files_closed + 1 >= args.files:
                        break            # this was the last file wanted
                    writer.roll(now)
                live.update(render(port, writer, ignored, started, now, args.files))
    except KeyboardInterrupt:
        pass
    except serial.SerialException as exc:
        print(f"\nLost the gateway: {exc}", file=sys.stderr)
        status = 1
    finally:
        writer.close()
        close_gateway(ser)

    print(f"\nSaved {writer.files_closed} file(s) with {writer.total:,} messages "
          f"in {writer.outdir.resolve()}")
    return status


if __name__ == "__main__":
    sys.exit(main())
