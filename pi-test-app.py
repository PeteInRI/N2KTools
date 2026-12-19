"""Phase 1: send a raw test frame at an interval and display all received frames."""
import argparse
import threading
import time

import can
from rich.live import Live
from rich.table import Table

TEST_ID = 0x18FF00A0


class RxTable:
    """Latest frame per CAN ID, safe to update from one thread and read from another."""

    def __init__(self):
        self._lock = threading.Lock()
        self._rows = {}

    def on_message(self, msg: can.Message) -> None:
        if msg.is_error_frame or msg.is_remote_frame:
            return
        with self._lock:
            row = self._rows.setdefault(
                (msg.arbitration_id, msg.is_extended_id), {"count": 0})
            row["count"] += 1
            row["last"] = time.monotonic()
            row["dlc"] = msg.dlc
            row["data"] = msg.data.hex(" ")

    def snapshot(self) -> dict:
        with self._lock:
            return {key: dict(row) for key, row in self._rows.items()}


def transmit_loop(bus, can_id: int, period: float, stop: threading.Event, stats: dict):
    counter = 0
    next_time = time.monotonic()
    while not stop.is_set():
        data = counter.to_bytes(4, "little") + bytes.fromhex("DEADBEEF")
        try:
            bus.send(can.Message(arbitration_id=can_id, data=data, is_extended_id=True))
            stats["tx"] += 1
        except can.CanError as exc:
            stats["error"] = str(exc)
        counter += 1
        next_time += period
        stop.wait(max(0.0, next_time - time.monotonic()))


def render(rx: RxTable, stats: dict, channel: str) -> Table:
    now = time.monotonic()
    title = f"{channel}  |  sent {stats['tx']} frames"
    if stats["error"]:
        title += f"  |  last send error: {stats['error']}"
    table = Table(title=title)
    for column in ("CAN ID", "Len", "Count", "Age (s)", "Data"):
        table.add_column(column)
    for (can_id, extended), row in sorted(rx.snapshot().items()):
        id_text = f"{can_id:08X}" if extended else f"{can_id:03X}"
        table.add_row(id_text, str(row["dlc"]), str(row["count"]),
                      f"{now - row['last']:.1f}", row["data"])
    return table


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", default="can0")
    parser.add_argument("--period", type=float, default=1.0, help="seconds between test frames")
    parser.add_argument("--id", type=lambda s: int(s, 0), default=TEST_ID,
                        help="CAN ID of the test frame, e.g. 0x18FF00A0")
    parser.add_argument("--no-tx", action="store_true", help="listen only")
    args = parser.parse_args()

    with can.Bus(interface="socketcan", channel=args.channel) as bus:
        rx = RxTable()
        stats = {"tx": 0, "error": ""}
        stop = threading.Event()
        notifier = can.Notifier(bus, [rx.on_message])
        if not args.no_tx:
            threading.Thread(target=transmit_loop, daemon=True,
                             args=(bus, args.id, args.period, stop, stats)).start()
        try:
            with Live(render(rx, stats, args.channel), refresh_per_second=4) as live:
                while True:
                    time.sleep(0.25)
                    live.update(render(rx, stats, args.channel))
        except KeyboardInterrupt:
            pass
        finally:
            stop.set()
            notifier.stop()


if __name__ == "__main__":
    main()
Run it:
python app.py                       # transmit every second, show everything
python app.py --period 0.1          # transmit at 10 Hz
python app.py --no-tx               # listen only
