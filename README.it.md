# FlexiSwitch-USB

[English](README.md) | Italiano

**Un interruttore comandato a distanza sulla linea di alimentazione di una porta USB: un computer, attraverso una sua connessione USB, può accendere e spegnere un dispositivo USB, leggere la corrente che il dispositivo assorbe e vedere quando la porta è in guasto. Il lato di controllo è isolato dalla linea commutata.**

![FlexiSwitch-USB, vista 3D della scheda](img/rendering.png)

## Stato

La revisione 1.1 è completa: schema, PCB, disegno di montaggio e file di produzione per JLCPCB. **Nessuno ha ancora costruito la revisione 1.1.** La revisione 1.0 è stata costruita e funziona. La revisione 1.1 ha un layout nuovo delle linee dati USB (vedi [Revisioni](#revisioni)). Il circuito non è cambiato: lo schema è ancora alla revisione 1.0.

Il firmware del microcontrollore STM32 è uno sketch Arduino: vedi [Firmware](#firmware).

## Caratteristiche

- **VBUS commutato**: l'interruttore di potenza TPS2001E accende e spegne la porta, con limitazione di corrente e uscita di guasto (2 A massimo).
- **Misura della corrente**: il sensore a effetto Hall ACS725 (±5 A, 264 mV/A) porta la corrente del dispositivo all'ADC del microcontrollore.
- **Lato di controllo isolato**: due fotoaccoppiatori PC817 e il sensore a effetto Hall sono le sole parti che attraversano la barriera. I due lati hanno masse diverse.
- **Linee dati non commutate**: D+ e D− vanno direttamente dall'host al dispositivo, come coppie differenziali da 90 Ω.
- **Senza il cavo di controllo la scheda è una semplice prolunga USB**: la porta è accesa.
- **Override manuale**: un commutatore a tre posizioni forza la porta accesa o spenta.
- **Controllo**: microcontrollore STM32F042F6, dispositivo USB full-speed senza quarzo, bootloader USB DFU scelto con un deviatore.
- Scheda: 2 layer, 1,6 mm, 49 × 80 mm, montata da JLCPCB.

## Come funziona

![Schema a blocchi](doc/block-diagram.it.svg)

I percorsi sono due, indipendenti:

- **Linea commutata.** L'host si collega a J3 (USB-C, `TO HOST`) e il dispositivo a J1 (USB-A, `TO DEVICE`). VBUS passa per l'interruttore di potenza U2 e per il sensore di corrente a effetto Hall U7. D+ e D− vanno direttamente da J3 a J1: si commuta solo l'alimentazione. Quando l'interruttore si apre, un dispositivo alimentato dal bus si scollega e si resetta.
- **Controllo.** Un computer si collega a J2 (USB-C). Il microcontrollore STM32F042F6, U1, è un dispositivo USB full-speed, alimentato da J2 attraverso il regolatore a 3,3 V U3.

I due lati hanno masse diverse (`GND_PASSTHROUGH` e `GND_CTRL`). Attraversano la barriera di isolamento solo questi componenti:

| Componente | Verso | Segnale |
|---|---|---|
| Fotoaccoppiatore U4 PC817 | controllo → interruttore | `USB_PORT_EN` (PA1) all'ingresso EN di U2 |
| Fotoaccoppiatore U6 PC817 | interruttore → controllo | uscita di guasto `FLT` di U2 verso `FAULT` (PA0) |
| Sensore di corrente U7 ACS725 | interruttore → controllo | corrente del dispositivo, come tensione su PA7 (ADC) |

Con PA1 basso il LED di U4 è acceso e porta basso l'EN di U2: la porta è spenta. Con PA1 alto, o quando il lato di controllo non è alimentato, R15 tira EN al VBUS dell'host: la porta è accesa. Quindi, senza il cavo USB di controllo, la scheda è una semplice prolunga USB.

## Comandi e indicatori

| Elemento | Funzione |
|---|---|
| D2, verde (`ENABLE`) | Porta accesa (PA1 alto) |
| D1, rosso (`ENABLE`) | Porta spenta (PA1 basso) |
| D3, verde (`POWER`) | Il lato di controllo è alimentato |
| SW3 `OVERRIDE` | Comando manuale della porta, letto dal firmware su PB1 (ADC) come tre livelli di tensione |
| SW2 `NORMAL` / `DFU` | BOOT0: avvio dalla flash o dal bootloader di sistema dell'STM32 (USB DFU su J2) |
| SW1 `RESET` | Reset del microcontrollore |

Posizioni di SW3 (tabella nello schema):

| Tensione su PB1 | Posizione | Funzione |
|---|---|---|
| Circa 0 V | `ON` | Porta forzata accesa |
| 0,5 × VCC (1,65 V) | centrale | Nessun override: la porta la comanda il computer |
| Circa VCC (3,3 V) | `OFF` | Porta forzata spenta |

## Connettori

| Rif. | Tipo | Funzione |
|---|---|---|
| J1 | USB-A, SMT | Verso il dispositivo (VBUS commutato) |
| J2 | USB-C | Controllo, verso il computer |
| J3 | USB-C | Verso l'host |
| J4 / J6 | 2×5, 1,27 mm, SMT (Samtec SHF-105 o FTSH-105) | SWD: due footprint nello stesso punto, se ne monta uno. Non montati di serie |
| J5 | 1×4, 2,00 mm | UART del microcontrollore: 3V3, TX (PA2), RX (PA3), GND. Non montato di serie |
| TP1–TP3 | Test point | PA4, PA5, PA6, non usati |
| TP4 | Test point | `USB_PORT_EN` |
| TP5 / TP6, TP7 | Test point | 3V3 / GND del lato di controllo |

## Firmware

Il firmware è lo sketch Arduino [`firmware/FlexiSwitch-USB/FlexiSwitch-USB.ino`](firmware/FlexiSwitch-USB/FlexiSwitch-USB.ino), per il core [STM32duino](https://github.com/stm32duino/Arduino_Core_STM32) (versione 2.11.0). Il computer vede la scheda come porta seriale USB (CDC) su J2.

| Tasto | Funzione |
|---|---|
| `1` | Porta accesa |
| `q` | Porta spenta |
| `e` | Avvia il log della corrente: un valore in mA ogni 500 ms |
| `d` | Ferma il log della corrente |

- Quando si apre la porta seriale, la scheda scrive l'elenco dei comandi e lo stato della porta.
- All'avvio il firmware spegne la porta e misura lo zero del sensore di corrente.
- Quando SW3 è in posizione `ON` o `OFF`, ha la precedenza sui comandi.
- Quando U2 segnala un guasto (sovracorrente o sovratemperatura, `FAULT` su PA0 attraverso U6), la scheda scrive `Fault: overcurrent or overtemperature on the port`, e `Fault cleared` quando finisce. Un guasto già presente quando si apre la porta seriale viene scritto dopo lo stato della porta. Il firmware non spegne la porta: U2 limita la corrente da solo.

Impostazioni nell'IDE Arduino (anche in [`sketch.yaml`](firmware/FlexiSwitch-USB/sketch.yaml) per `arduino-cli`): scheda "Generic STM32F0 series", Board part number "Generic F042F6Px", U(S)ART support "Enabled (no generic 'Serial')", USB support "CDC (generic 'Serial' supersede U(S)ART)", Optimize "Smallest (-Os) with LTO", Upload method "STM32CubeProgrammer (DFU)". Con la 'Serial' generica sulla U(S)ART lo sketch non sta nei 6 KB di RAM.

Per caricarlo: SW2 su `DFU`, collegare J2, premere SW1 `RESET` e caricare. Poi SW2 su `NORMAL` e premere di nuovo SW1.

## Produzione

I file per JLCPCB sono in [`FlexiSwitch-USB/production/`](FlexiSwitch-USB/production/). Li genera il plugin KiCad [Fabrication Toolkit](https://github.com/bennymeg/Fabrication-Toolkit) (impostazioni in `FlexiSwitch-USB/fabrication-toolkit-options.json`):

- `FlexiSwitch-USB_1.1.zip`: Gerber e forature;
- `bom.csv` e `positions.csv`: BOM con i codici LCSC e piazzamento per il montaggio da JLCPCB. `positions.csv` ha anche le parti che non sono nella BOM: JLCPCB non le monta;
- `designators.csv` e `netlist.ipc`: elenco dei riferimenti e netlist IPC-D-356 per il collaudo elettrico della scheda nuda.

Il disegno di montaggio [`FlexiSwitch-USB-assembly.pdf`](FlexiSwitch-USB/FlexiSwitch-USB-assembly.pdf) mostra le parti sul lato superiore, quelle da saldare a mano e quelle non montate.

Componenti fuori dalla BOM JLCPCB, da saldare a mano: SW1, SW2, SW3 (a foro passante), U7 (ACS725), C3 (150 µF al tantalio, KEMET T490A157M004ATE800).

Non montati: Y1, C10, C11 (quarzo da 8 MHz e i suoi condensatori: l'USB funziona senza quarzo), J4, J5, J6.

## Revisioni

| Revisione | Modifiche |
|---|---|
| 0.9 | Prima versione, senza isolamento. Prodotta e montata a luglio 2025 (tag `v0.9`). |
| 1.0 | Lato di controllo isolato, sensore di corrente a effetto Hall, commutatore OVERRIDE. Costruita, funziona (tag `v1.0`). |
| 1.1 | Layout nuovo delle linee dati USB: coppie differenziali da 90 Ω con la massa ai due lati. Footprint e simboli dalle librerie di KiCad 10. Stesso circuito della 1.0. |

## File

- [`FlexiSwitch-USB/`](FlexiSwitch-USB/): progetto KiCad 10, librerie di simboli e footprint del progetto, modelli 3D ([fonti e licenze](FlexiSwitch-USB/3d_models/README.md)), PDF dello schema [`FlexiSwitch-USB.pdf`](FlexiSwitch-USB/FlexiSwitch-USB.pdf), disegno di montaggio [`FlexiSwitch-USB-assembly.pdf`](FlexiSwitch-USB/FlexiSwitch-USB-assembly.pdf) e file di produzione.
- [`firmware/FlexiSwitch-USB/`](firmware/FlexiSwitch-USB/): sketch Arduino del microcontrollore.
- [`doc/`](doc/): schema a blocchi.
- [`tools/pcb/assembly_pdf.py`](tools/pcb/assembly_pdf.py): genera il disegno di montaggio dallo strato F.Fab (`python3 tools/pcb/assembly_pdf.py FlexiSwitch-USB/FlexiSwitch-USB.kicad_pcb FlexiSwitch-USB/FlexiSwitch-USB-assembly.pdf`). Richiede KiCad 10 (modulo Python `pcbnew` e `kicad-cli`) e `rsvg-convert`.

## Licenza

L'hardware è sotto licenza [CERN-OHL-S v2](LICENSE). Il firmware in `firmware/` è sotto licenza [MIT](firmware/LICENSE). I modelli 3D di terzi non sono coperti da questa licenza: vedi [`FlexiSwitch-USB/3d_models/README.md`](FlexiSwitch-USB/3d_models/README.md).
