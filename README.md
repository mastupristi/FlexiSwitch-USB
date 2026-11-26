# FlexiSwitch-USB

English | [Italiano](README.it.md)

**A remote-controlled switch for the power line of a USB port: a computer can turn a USB device on and off through its own USB connection, read the current that the device takes, and see when the port is in fault. The control side is isolated from the switched line.**

![FlexiSwitch-USB, 3D view of the board](img/rendering.png)

## Status

Revision 1.1 is complete: schematic, PCB layout, assembly drawing and JLCPCB production files. **Nobody has built revision 1.1 yet.** Revision 1.0 was built and works. Revision 1.1 has a new layout of the USB data lines (see [Revisions](#revisions)). The circuit did not change: the schematic is still revision 1.0.

The firmware for the STM32 microcontroller is an Arduino sketch: see [Firmware](#firmware).

## Key features

- **Switched VBUS**: the TPS2001E power switch turns the port on and off, with current limit and fault output (2 A maximum).
- **Current measurement**: the ACS725 Hall-effect sensor (±5 A, 264 mV/A) gives the current of the device to the ADC of the microcontroller.
- **Isolated control side**: two PC817 optocouplers and the Hall-effect sensor are the only parts across the barrier. The two sides have different grounds.
- **Data lines not switched**: D+ and D− go directly from the host to the device, as 90 Ω differential pairs.
- **Without the control cable the board is a plain USB extension**: the port is on.
- **Manual override**: a three-position switch forces the port on or off.
- **Control**: STM32F042F6 microcontroller, full-speed USB device without a crystal, USB DFU bootloader selected with a switch.
- Board: 2 layers, 1.6 mm, 49 × 80 mm, assembled by JLCPCB.

## How it works

![Block diagram](doc/block-diagram.en.svg)

There are two independent paths:

- **Switched line.** The host connects to J3 (USB-C, `TO HOST`) and the device connects to J1 (USB-A, `TO DEVICE`). VBUS goes through the power switch U2 and the Hall-effect current sensor U7. D+ and D− go directly from J3 to J1: only the power is switched. When the switch opens, a bus-powered device is disconnected and is reset.
- **Control.** A computer connects to J2 (USB-C). The STM32F042F6 microcontroller U1 is a full-speed USB device, supplied from J2 through the 3.3 V regulator U3.

The two sides have different grounds (`GND_PASSTHROUGH` and `GND_CTRL`). Only these components cross the isolation barrier:

| Component | Direction | Signal |
|---|---|---|
| U4 PC817 optocoupler | control → switch | `USB_PORT_EN` (PA1) to the EN input of U2 |
| U6 PC817 optocoupler | switch → control | fault output `FLT` of U2 to `FAULT` (PA0) |
| U7 ACS725 current sensor | switch → control | current of the device, as a voltage on PA7 (ADC) |

When PA1 is low, the LED of U4 is on and pulls EN of U2 low: the port is off. When PA1 is high, or when the control side has no power, R15 pulls EN to VBUS of the host: the port is on. Thus, without the control USB cable the board is a plain USB extension.

## Controls and indicators

| Item | Function |
|---|---|
| D2, green (`ENABLE`) | Port on (PA1 high) |
| D1, red (`ENABLE`) | Port off (PA1 low) |
| D3, green (`POWER`) | The control side has power |
| SW3 `OVERRIDE` | Manual control of the port, read by the firmware on PB1 (ADC) as three voltage levels |
| SW2 `NORMAL` / `DFU` | BOOT0: start from the flash or from the system bootloader of the STM32 (USB DFU on J2) |
| SW1 `RESET` | Reset of the microcontroller |

Positions of SW3 (table in the schematic):

| Voltage on PB1 | Position | Function |
|---|---|---|
| Near 0 V | `ON` | Port forced on |
| 0.5 × VCC (1.65 V) | middle | No override: the computer controls the port |
| Near VCC (3.3 V) | `OFF` | Port forced off |

## Connectors

| Ref. | Type | Function |
|---|---|---|
| J1 | USB-A, SMT | To the device (switched VBUS) |
| J2 | USB-C | Control, to the computer |
| J3 | USB-C | To the host |
| J4 / J6 | 2×5, 1.27 mm, SMT (Samtec SHF-105 or FTSH-105) | SWD: two footprints on the same place, fit one. Not fitted by default |
| J5 | 1×4, 2.00 mm | UART of the microcontroller: 3V3, TX (PA2), RX (PA3), GND. Not fitted by default |
| TP1–TP3 | Test points | PA4, PA5, PA6, not used |
| TP4 | Test point | `USB_PORT_EN` |
| TP5 / TP6, TP7 | Test points | 3V3 / GND of the control side |

## Firmware

The firmware is the Arduino sketch [`firmware/FlexiSwitch-USB/FlexiSwitch-USB.ino`](firmware/FlexiSwitch-USB/FlexiSwitch-USB.ino), for the [STM32duino](https://github.com/stm32duino/Arduino_Core_STM32) core (version 2.11.0). The computer sees the board as a USB serial port (CDC) on J2.

| Key | Function |
|---|---|
| `1` | Port on |
| `q` | Port off |
| `e` | Start the current log: one value in mA every 500 ms |
| `d` | Stop the current log |

- When the serial port is opened, the board prints the list of commands and the state of the port.
- At start-up the firmware turns the port off and measures the zero of the current sensor.
- When SW3 is in the `ON` or `OFF` position, it has priority over the commands.
- When U2 signals a fault (overcurrent or overtemperature, `FAULT` on PA0 through U6), the board prints `Fault: overcurrent or overtemperature on the port`, and `Fault cleared` when it ends. A fault that is active when the serial port is opened is printed after the state of the port. The firmware does not turn the port off: U2 limits the current by itself.

Settings in the Arduino IDE (also in [`sketch.yaml`](firmware/FlexiSwitch-USB/sketch.yaml) for `arduino-cli`): board "Generic STM32F0 series", Board part number "Generic F042F6Px", U(S)ART support "Enabled (no generic 'Serial')", USB support "CDC (generic 'Serial' supersede U(S)ART)", Optimize "Smallest (-Os) with LTO", Upload method "STM32CubeProgrammer (DFU)". With the generic U(S)ART 'Serial', the sketch does not fit in the 6 KB of RAM.

To upload: set SW2 to `DFU`, connect J2, press SW1 `RESET` and upload. Then set SW2 to `NORMAL` and press SW1 again.

## Production

The files for JLCPCB are in [`FlexiSwitch-USB/production/`](FlexiSwitch-USB/production/). The KiCad plugin [Fabrication Toolkit](https://github.com/bennymeg/Fabrication-Toolkit) makes them (settings in `FlexiSwitch-USB/fabrication-toolkit-options.json`):

- `FlexiSwitch-USB_1.1.zip`: Gerber and drill files;
- `bom.csv` and `positions.csv`: BOM with the LCSC codes and placement for the JLCPCB assembly. `positions.csv` also has the parts that are not in the BOM: JLCPCB does not assemble them;
- `designators.csv` and `netlist.ipc`: list of the designators and IPC-D-356 netlist for the electrical test of the bare board.

The assembly drawing [`FlexiSwitch-USB-assembly.pdf`](FlexiSwitch-USB/FlexiSwitch-USB-assembly.pdf) shows the parts on the top side, the parts to solder by hand and the parts that are not fitted.

Components that are not in the JLCPCB BOM and are soldered by hand: SW1, SW2, SW3 (through-hole), U7 (ACS725), C3 (150 µF tantalum, KEMET T490A157M004ATE800).

Not fitted: Y1, C10, C11 (8 MHz crystal and its capacitors: USB works without a crystal), J4, J5, J6.

## Revisions

| Revision | Changes |
|---|---|
| 0.9 | First version, without isolation. Built and assembled in July 2025 (tag `v0.9`). |
| 1.0 | Isolated control side, Hall-effect current sensor, OVERRIDE switch. Built, it works (tag `v1.0`). |
| 1.1 | New layout of the USB data lines: 90 Ω differential pairs with ground on both sides. Footprints and symbols from the KiCad 10 libraries. Same circuit as 1.0. |

## Files

- [`FlexiSwitch-USB/`](FlexiSwitch-USB/): KiCad 10 project, project symbol and footprint libraries, 3D models ([sources and licenses](FlexiSwitch-USB/3d_models/README.md)), schematic PDF [`FlexiSwitch-USB.pdf`](FlexiSwitch-USB/FlexiSwitch-USB.pdf), assembly drawing [`FlexiSwitch-USB-assembly.pdf`](FlexiSwitch-USB/FlexiSwitch-USB-assembly.pdf) and production files.
- [`firmware/FlexiSwitch-USB/`](firmware/FlexiSwitch-USB/): Arduino sketch of the microcontroller.
- [`doc/`](doc/): block diagram.
- [`tools/pcb/assembly_pdf.py`](tools/pcb/assembly_pdf.py): makes the assembly drawing from the F.Fab layer (`python3 tools/pcb/assembly_pdf.py FlexiSwitch-USB/FlexiSwitch-USB.kicad_pcb FlexiSwitch-USB/FlexiSwitch-USB-assembly.pdf`). It needs KiCad 10 (Python module `pcbnew` and `kicad-cli`) and `rsvg-convert`.

## License

The hardware is under the [CERN-OHL-S v2](LICENSE). The firmware in `firmware/` is under the [MIT license](firmware/LICENSE). The third-party 3D models are not covered by this license: see [`FlexiSwitch-USB/3d_models/README.md`](FlexiSwitch-USB/3d_models/README.md).
