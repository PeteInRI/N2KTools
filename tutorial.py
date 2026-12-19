#workspace to test out while I learn
#simple code to read messages from the network and print them

import can

with can.Bus(interface="socketcan", channel="can0") as bus:
    print("Listening on can0. Ctrl+C to stop.")
    try:
        for msg in bus:
            print(
                f"{msg.timestamp:.3f}  id=0x{msg.arbitration_id:08X}  "
                f"ext={msg.is_extended_id}  len={msg.dlc}  data={msg.data.hex(' ')}"
            )
    except KeyboardInterrupt:
        pass