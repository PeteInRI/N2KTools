import can

TEST_ID = 0x18FF00A0   # extended ID, source address A0

with can.Bus(interface="socketcan", channel="can0") as bus:
    msg = can.Message(
        arbitration_id=TEST_ID,
        data=[0, 1, 2, 3, 4, 5, 6, 7],
        is_extended_id=True,
    )
    bus.send(msg)
    print(f"Sent: {msg}")
