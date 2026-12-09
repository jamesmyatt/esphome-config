# ESP IR Transceiver

## [ESP32-IR-TR-WIFI-v1.1](esp32_ir_tr_wifi_v1_1.yaml)

Minimal IR RX/TX board with ESP32 classic.
Suitable for both IR and Bluetooth proxy.

- [Config](esp32_ir_tr_wifi_v1_1.yaml)
- [Schematic](esp32-v1_1/esp32_ir_tr_wifi.pdf) - reverse engineered

![ESP32-IR-TR-WIFI-v1.1 photo with annotations](esp32_ir_tr_wifi_v1_1_annotated.png)

**Notes**

USB port is for power only.

USB-C port is missing CC resistors by default,
so may not work with USB PD power supplies and USB-C to -C cables.
However, this can be avoided by using a USB-A to -C cable, or
fixed by fitting 5.1k resistors to the empty 0603 footprints.

External USB-Serial adapter is required for initial flashing.
To put it in upload mode,
connect IO0 to GND before applying power,
then upload the firmware over serial.
Later upgrades can be done OTA.

IR_RX power supply is not filtered,
so may result in spurious detections.
However, this is probably fixable by modifying board.

IR_TX has no current limiting resistor,
so may result in voltage sag during transmit.
However, this is probably fixable by adding a capacitor.

The D5 footprint appears to be not connected to anything at one end.

Some posts claim that GPIO21 must be high
for the IR components to be powered,
but I don't see any evidence on the boards.
