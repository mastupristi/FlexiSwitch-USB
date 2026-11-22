# FlexiSwitch-USB

[English](README.md)

Un interruttore comandato a distanza sulla linea di alimentazione di una porta USB: un computer, attraverso una sua connessione USB, può accendere e spegnere un dispositivo USB, leggere la corrente che il dispositivo assorbe e vedere quando la porta è in guasto. Il lato di controllo è isolato dalla linea commutata.

![FlexiSwitch-USB, vista 3D della scheda](img/rendering.png)

## Stato

- La prima versione, senza isolamento, è stata prodotta e montata (luglio 2025): tag `v0.9`.
- La revisione 1.0 aggiunge l'isolamento del lato di controllo, il sensore di corrente e il commutatore OVERRIDE. Schema, layout e file di produzione sono in questo repository.

Il firmware non è in questo repository. È scritto con Arduino per il microcontrollore STM32.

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

## Produzione

La scheda è pensata per JLCPCB con montaggio SMT. I file sono in `FlexiSwitch-USB/production/`. Sono generati con il plugin di KiCad [Fabrication Toolkit](https://github.com/bennymeg/JLC-Plugin-for-KiCad), con le opzioni in `FlexiSwitch-USB/fabrication-toolkit-options.json`:

- `FlexiSwitch-USB_1.0.zip`: Gerber e file di foratura;
- `bom.csv`: BOM con i codici LCSC;
- `positions.csv`: posizioni dei componenti;
- `designators.csv`: elenco dei riferimenti;
- `netlist.ipc`: netlist IPC-D-356 per il collaudo elettrico.

Componenti fuori dalla BOM JLCPCB, da saldare a mano: SW1, SW2, SW3 (a foro passante), U7 (ACS725), C3 (150 µF al tantalio, KEMET T490A157M004ATE800).

Non montati: Y1, C10, C11 (quarzo da 8 MHz e i suoi condensatori: l'USB funziona senza quarzo), J4, J5, J6.

## Contenuto del repository

| Percorso | Contenuto |
|---|---|
| `FlexiSwitch-USB/` | Progetto KiCad: schema, PCB, libreria dei simboli del progetto |
| `FlexiSwitch-USB/FlexiSwitch-USB.pdf` | Schema in PDF |
| `FlexiSwitch-USB/FlexiSwitch-USB.pretty/` | Footprint del progetto |
| `FlexiSwitch-USB/3d_models/` | Modelli 3D di terzi, con fonte e licenza |
| `FlexiSwitch-USB/production/` | File di produzione |
| `doc/` | Schema a blocchi |

Il progetto richiede KiCad 10: il PCB è salvato nel formato di KiCad 10. Lo schema è stato fatto con KiCad 9. I modelli 3D standard di KiCad sono indicati con `${KICAD9_3DMODEL_DIR}`: con KiCad 10, definire questo percorso in *Preferenze → Configura percorsi* per vederli nel visualizzatore 3D.

## Licenza

L'hardware è rilasciato con licenza [CERN-OHL-S v2](LICENSE). I modelli 3D di terzi non sono sotto questa licenza: vedere [`FlexiSwitch-USB/3d_models/README.md`](FlexiSwitch-USB/3d_models/README.md).
