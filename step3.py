import can

with can.Bus(interface="socketcan", channel="can0") as bus:
    print("Listening on can0. Ctrl+C to stop.")
    try:
        for msg in bus:
            print(f"{msg.timestamp:.3f}  {msg.arbitration_id:08X}  "
                  f"[{msg.dlc}]  {msg.data.hex(' ')}")
    except KeyboardInterrupt:
        pass