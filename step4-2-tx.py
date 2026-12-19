#use this to test the recording function
# increase the data rate to see how fast recording will proceed without loosing frames
# data field has a counter, so missed frames will show up

import time

import can

TEST_ID = 0x18FF00A0
PERIOD = 1.0   # seconds between frames

with can.Bus(interface="socketcan", channel="can0") as bus:
    print(f"Sending every {PERIOD} s. Ctrl+C to stop.")
    counter = 0
    next_time = time.monotonic()
    try:
        while True:
            # 4 counter bytes (little-endian) followed by a fixed marker.
            data = counter.to_bytes(4, "little") + bytes.fromhex("DEADBEEF")
            try:
                bus.send(can.Message(arbitration_id=TEST_ID, data=data,
                                     is_extended_id=True))
                print(f"sent #{counter}")
            except can.CanError as exc:
                print(f"send failed: {exc}")
            counter += 1
            next_time += PERIOD
            time.sleep(max(0.0, next_time - time.monotonic()))
    except KeyboardInterrupt:
        pass
