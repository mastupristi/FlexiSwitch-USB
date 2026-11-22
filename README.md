# FlexiSwitch-USB

[Italiano](README.it.md)

A remote-controlled switch for the power line of a USB port: a computer can turn a USB device on and off through its own USB connection, read the current that the device takes, and see when the port is in fault. The control side is isolated from the switched line.

![FlexiSwitch-USB, 3D view of the board](img/rendering.png)

## Status

- The first version, without isolation, was manufactured and assembled (July 2025): tag `v0.9`.
- Revision 1.0 adds the isolation of the control side, the current sensor and the OVERRIDE switch. The schematic, the layout and the production files are in this repository.

The firmware is not in this repository. It is written with Arduino for the STM32 microcontroller.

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

## Production

The board is made for JLCPCB with SMT assembly. The files are in `FlexiSwitch-USB/production/`. They are generated with the KiCad plugin [Fabrication Toolkit](https://github.com/bennymeg/JLC-Plugin-for-KiCad), with the options in `FlexiSwitch-USB/fabrication-toolkit-options.json`:

- `FlexiSwitch-USB_1.0.zip`: Gerber and drill files;
- `bom.csv`: BOM with the LCSC codes;
- `positions.csv`: component positions;
- `designators.csv`: list of the designators;
- `netlist.ipc`: IPC-D-356 netlist for the electrical test.

Components that are not in the JLCPCB BOM and are soldered by hand: SW1, SW2, SW3 (through-hole), U7 (ACS725), C3 (150 µF tantalum, KEMET T490A157M004ATE800).

Not fitted: Y1, C10, C11 (8 MHz crystal and its capacitors: USB works without a crystal), J4, J5, J6.

## Repository content

| Path | Content |
|---|---|
| `FlexiSwitch-USB/` | KiCad project: schematic, PCB, project symbol library |
| `FlexiSwitch-USB/FlexiSwitch-USB.pdf` | Schematic in PDF |
| `FlexiSwitch-USB/FlexiSwitch-USB.pretty/` | Project footprints |
| `FlexiSwitch-USB/3d_models/` | Third-party 3D models, with their source and license |
| `FlexiSwitch-USB/production/` | Production files |
| `doc/` | Block diagram |

The project needs KiCad 10: the PCB is saved in the KiCad 10 format. The schematic was made with KiCad 9. The KiCad standard 3D models are referenced with `${KICAD9_3DMODEL_DIR}`: with KiCad 10, define this path in *Preferences → Configure Paths* to see them in the 3D viewer.

## License

The hardware is released under the [CERN-OHL-S v2](LICENSE) license. The third-party 3D models are not under this license: see [`FlexiSwitch-USB/3d_models/README.md`](FlexiSwitch-USB/3d_models/README.md).
