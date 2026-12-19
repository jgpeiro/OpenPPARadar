# OpenPPARadar, revision C, by Opus 5.5

A 26 GHz passive phased array radar for short-range civil use, designed with open-source tools.
Status: field models, schematics, the layout of all three boards and simulations of the finished copper are done. Nothing has been built or measured.

Start with `docs/OpenPPARadar_Detailed_Design_Document_RevC.pdf`.

| Folder | Content |
|---|---|
| `docs` | Design document with all schematics in appendix A |
| `kicad/ppar_channel` | Channel test board, the first board to build |
| `kicad/ppar_array` | Array board, built twice: transmit and receive |
| `kicad/ppar_core` | Oscillator, transmitter, receiver, converter, FPGA module, power |
| `fabrication` | Gerbers, drill files, positions, parts lists, STEP, layer PDFs, check reports. Read `READ_ME_FIRST.txt` |
| `layout` | Scripts for footprints, placement, routing and checks |
| `pictures` | 3D pictures of the boards |
| `em` | 3D field models in EMerge and openEMS, with the results |
| `board_sim` | Supply drop, temperature and diode switching on the finished boards |
| `calc` | Link budget, beams, whole-board calculation, simulated scene |
| `sim` | Oscillator loop and receiver filter |
| `figures` | Figures of the document |

Open the `.kicad_pro` files with KiCad 10. The scripts contain paths of the computer they ran on. The largest field result files are not included; `em/finals.py` produces them again.

## The boards

| | Channel test board | Array board | Core board |
|---|---|---|---|
| Size | 112 x 64 mm | 124 x 80 mm | 156 x 92 mm |
| Layers | 6 | 6 | 4 |
| Parts | 59 | 375 | 264 |
| KiCad checks of schematic and layout | 0 messages | 0 messages | 0 messages |

![Core board](pictures/core_persp.png)
![Array board, RF side](pictures/array_persp.png)
![Array board, antenna side](pictures/array_bot.png)
![Channel test board](pictures/channel_top.png)

## Changed since revision B
- The only ground of the converter U402 is now connected.
- Two pad resistors on the core board moved, which cut the reflection before the power amplifier from -14 to -23 dB.
- A copper area carries the 3.3 V supply to the arrays. The drop fell from 62 to 13 mV.
- The FPGA pins were assigned again to suit the layout: `fabrication/core/core_fpga_pins.lpf`.

## What the housing must provide
- A thermal pad under the power amplifier and the oscillator.
- An absorber strip between the two array boards.
- A cover 2.5 mm above the 26 GHz lines of the core board, or absorber in it.

## Before you order or switch on
- Four land patterns are estimates: the LC4 and LC3B packages, the 2.92 mm connector and the module socket. The oscillator Y101 has no final part number.
- Check every pin list against the full data sheets.
- 26 GHz is not a licence-free band in Europe. Do not transmit outdoors without a permit.
- Radars with electronically steered antennas are export-controlled in the EU. See section 3 of the document.

## Licence
Copyright 2026, the OpenPPARadar authors.

This source describes open hardware and is licensed under the CERN Open Hardware Licence Version 2, Strongly Reciprocal (CERN-OHL-S-2.0). The full text is in `LICENSE.txt`. You may redistribute and modify this source and make products using it under the terms of that licence.

This source is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. See the licence for the conditions.

Source location: add the address of the public repository here before publishing.
