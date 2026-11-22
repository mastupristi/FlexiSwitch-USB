# Third-party 3D models

The CERN-OHL-S v2 license of the project does **not** apply to the files in this folder or to the 3D model embedded in the `UB001G-4G` footprint. They belong to their authors, and the conditions of their publication continue to apply. They are here only to show the components in the KiCad 3D viewer. The files are not modified. The footprints in `../FlexiSwitch-USB.pretty/` set the position and the rotation of each model.

| File | Component | Used by | Source | License |
|---|---|---|---|---|
| `0S103011MA7QP1.stp` | C&K OS103011MA7QP1, slide switch SP3T | SW3, footprint `SW_Slide_SP3T_Angled_CK_OS103011MA7Q` | SamacSys ECAD model archive, part ID 805648 | Not given in the file: the SamacSys (Component Search Engine) terms of use apply |
| `FTSH-105-01-L-DV-K-A.stp`, `.wrl` | Samtec FTSH-105-01-L-DV-K-A | J6, footprint `FTSH-105-01-L-DV-K-A` (not fitted) | Samtec, made with CADENAS PARTsolutions (file header) | [CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/), given in the file header |
| `SHF-105-01-L-D-SM-LC.stp`, `.wrl` | Samtec SHF-105-01-L-D-SM-LC | J4, footprint `SHF-105-01-L-D-SM-LC` (not fitted) | Samtec, made with CADENAS PARTsolutions (file header) | [CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/), given in the file header |
| `629104190121.stp`, embedded in the footprint `UB001G-4G` | USB 2.0 type A receptacle, horizontal SMT | J1 | The name is the Würth Elektronik part number 629104190121 (WR-COM USB type A). The model probably comes from the Würth Elektronik WR-USB library | Not given: the Würth Elektronik terms of use apply |

If a model is not available, KiCad still opens the board. The 3D viewer then does not show that component.
