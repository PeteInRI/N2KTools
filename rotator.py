"""Write text lines to numbered files, moving to a new file on a fixed schedule."""
import time
from datetime import datetime, timezone
from pathlib import Path


class RotatingWriter:
    def __init__(self, outdir, duration: float, prefix: str = "n2k"):
        self.outdir = Path(outdir)
        self.outdir.mkdir(parents=True, exist_ok=True)
        self.duration = duration     # seconds per file
        self.prefix = prefix
        self.path = None             # final name of the current file
        self.deadline = 0.0          # time.monotonic() value when this file is due
        self.index = 0               # files opened so far
        self.files_closed = 0
        self.count = 0               # lines in the current file
        self.total = 0               # lines in all files
        self._part = None
        self._file = None
        self._last_flush = 0.0

    def open_new(self, start: float) -> None:
        """Open the next file. `start` is the monotonic time its period begins."""
        self.index += 1
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        self.path = self.outdir / f"{self.prefix}_{stamp}_{self.index:03d}.txt"
        self._part = self.path.with_name(self.path.name + ".part")
        self._file = open(self._part, "w", encoding="ascii", newline="\n")
        self.count = 0
        self.deadline = start + self.duration
        self._last_flush = time.monotonic()

    def write(self, text: str) -> None:
        self._file.write(text + "\n")
        self.count += 1
        self.total += 1
        now = time.monotonic()
        if now - self._last_flush >= 1.0:
            self._file.flush()
            self._last_flush = now

    def due(self, now: float) -> bool:
        return now >= self.deadline

    def roll(self, now: float) -> None:
        """Close the current file and open the next, keeping the schedule gap-free."""
        start = self.deadline if now < self.deadline + self.duration else now
        self.close()
        self.open_new(start)

    def close(self) -> None:
        if self._file is None:
            return
        self._file.close()
        self._file = None
        self._part.replace(self.path)   # .part -> .txt marks the file as complete
        self.files_closed += 1
