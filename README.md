# OpenPPARadar, by Opus 5.5

An open-source 26 GHz radar that steers its beam electronically, with no moving parts. This folder holds the whole design: calculations, 3D field models, schematics, three laid-out boards, fabrication files, and the scripts that made them. Only free software was used.

![Array board and core board, drawn by KiCad](images/01_boards.png)

> **Status: revision C.1, 19 December 2026. Designed and simulated, not built.**
> Every performance figure on this page is simulated or calculated. Do not order boards before the points under [Before you order boards](#before-you-order-boards) are settled.

**Contents**

- [What it is](#what-it-is)
- [Results at a glance](#results-at-a-glance)
- [How the radar works](#how-the-radar-works)
- [The antenna array](#the-antenna-array)
- [The core board](#the-core-board)
- [The three boards](#the-three-boards)
- [Simulations of the finished boards](#simulations-of-the-finished-boards)
- [Safety and rules](#safety-and-rules)
- [From echoes to a picture](#from-echoes-to-a-picture)
- [How far to trust the results](#how-far-to-trust-the-results)
- [Before you order boards](#before-you-order-boards)
- [What is in this folder](#what-is-in-this-folder)
- [Open the project](#open-the-project)
- [Run the calculations again](#run-the-calculations-again)
- [Next steps](#next-steps)
- [Licence](#licence)

## What it is

OpenPPARadar is a teaching and research instrument for civil use. It can watch a yard or a road, count people and vehicles, spot small drones, and show how phased arrays work. It is not meant for use on vehicles or aircraft, for guidance or weapons, or as a certified safety device.

The name stands for **passive phased array**. The transmit power is made in one central place, and the receiver noise is set in one central place. Behind each antenna column there are only phase shifters, which make no power. An *active* array has an amplifier at every element instead.

The passive form is simple, cheap and easy to study. Its price is loss: everything between the antenna and the central amplifiers counts twice, once on the way out and once on the way back. Here that is 6.1 dB each way.

## Results at a glance

| Quantity | Target | Result | How it was found |
|---|---|---|---|
| Band | 25.75–26.25 GHz | Met | 3D field model |
| Beam steering, azimuth | ±45° | 21 beams from −45° to +45° | Array calculation |
| Beam width | ≤ 8° | 7.2° straight ahead, 10° at 45°; 14° high | Array calculation, 3D field model |
| Sidelobes, transmit and receive together | ≤ −28 dB | −33.7 dB at worst; −30.7 dB or lower in 95% of cases with random errors | 3D parts joined in one calculation |
| Antenna gain, each array | – | 24.5 dBi | 3D field model |
| Range, person | ≥ 500 m | 740 m straight ahead, 630 m at 45° | Radar equation, 9 of 10 looks |
| Range, car / small drone | – | 1310 m / 240 m straight ahead | The same |
| Range cell | ≤ 1 m | 2.0, 1.0 or 0.37 m, depending on the mode | Sweep width |
| Speed cell and limit | ≤ 1 m/s, ±30 m/s | 0.7 m/s, ±45 m/s | 128 sweeps of 64 µs |
| Full scan | ≥ 4 per second | 5.7 per second | Timing |
| Radiated power (EIRP) | – | 45 dBm (35 W) at full power | Loss budget |
| Supply | 12 V, ≤ 20 W | About 12 W; 16 W with every diode on | Power budget |
| KiCad checks of all three boards | 0 messages | 0 messages | KiCad 10.0.6 |

The range depends on the mode. The Standard mode shows 430 m, the Long mode 870 m. Seeing a car at 1300 m would need a slower sweep or faster sampling.

## How the radar works

![Block diagram](images/02_block_diagram.png)

*Blue is the 26 GHz signal, orange the oscillator, green the received low-frequency signal and violet the control.*

1. The oscillator makes a tone near 26 GHz whose frequency rises in a straight line, again and again.
2. A splitter sends part of it to the power amplifier and the rest to the mixer of the receiver.
3. The transmit array shapes it into a narrow beam and points that beam.
4. An echo comes back late, so its frequency is a little lower than the one being sent at that moment. The receive array collects it.
5. The mixer compares the two. The difference is a low tone, and its frequency tells the distance.
6. A converter samples the tone. The FPGA sends the samples to a PC, which works out range, speed and angle.

![Sweep and beam timing](images/03_sweep_and_timing.png)

*Each beam lasts 128 sweeps, about 8 ms. One scan of 21 beams takes 0.18 s.*

The transmitter runs all the time, so it needs its own antenna. A passive array works equally well in both directions, so **one board design is built twice**: once for transmitting and once for receiving.

![Arrangement of the boards](images/04_arrangement.png)

![Signal against range](images/05_range.png)

*The dashed line marks the signal needed to see a target in 9 of 10 looks. Clear air is assumed. In rain of 10 mm per hour the range for a person drops to 660 m.*

## The antenna array

### Columns

![Antenna column](images/06_antenna_column.png)

*Top: field under one column at one instant. All seven patches are in step, so they radiate together.*

Each array has 16 columns, 6 mm apart, with seven copper patches in each. The columns are printed on the front of the board. A pin through the board feeds the centre patch from the circuits on the back.

![Column fed through the board](images/07_column_with_pin.png)

### Phase shifters

The beam turns when the waves from neighbouring columns leave slightly out of step. Every column therefore has a phase shifter with three bits: 180°, 90° and 45°. That gives eight steps.

![Principle of the phase shifter](images/08_phase_shifter.png)

Two PIN diodes in each bit act as switches. They make the reflected path longer or shorter, and that shifts the phase. Both arrays together hold 192 diodes.

![Field strength in one channel](images/09_field_strength_channel.png)

*Field strength in one complete channel at 26 GHz, with the diodes (blue squares) off and conducting. White lines are the copper. When the diodes conduct, the wave also fills the stubs behind them.*

![One channel in 3D](images/10_channel_results.png)

*The same channel at one instant, and its results. The eight states lie within 6.2° of an even pattern at 26 GHz (3.0° rms) and lose 1.8 to 2.9 dB.*

### Divider

![1:16 divider](images/11_divider_results.png)

A printed divider splits the signal to the 16 columns. The outer columns get less power, which keeps the sidelobes low. It loses 1.3 dB beyond the split. The power at the outputs is within 0.2 dB of the plan and the phase within 2°.

![Field strength in the divider](images/12_field_strength_divider.png)

*The colour gets darker towards column 16, because less power goes there on purpose.*

### Beams

![Seven of the 21 beams](images/13_beam_steering.png)

Three bits cannot hit every phase exactly. The rounding errors make extra sidelobes. A constant phase added to all columns moves these lobes without moving the beam. The transmit and receive arrays use different constants, so their sidelobes fall in different places.

![Beams of the whole board](images/14_beams_whole_board.png)

*Beams of the complete board. The 3D results of the divider, 16 channels and coupled columns were joined in one calculation, with every reflection between them.*

## The core board

| Block | Main part | Task |
|---|---|---|
| Oscillator | HMC739 with ADF4159 | Makes the sweeps, locked to an 80 MHz crystal oscillator |
| Power amplifier | HMC863A | +27 dBm for the transmit array |
| Mixer driver | HMC383 | Drives the mixer with +17 dBm |
| Low-noise amplifier | ADL8142 | 29 dB gain, 1.8 dB noise figure |
| Mixer | HMC524A | Turns the echo into two low-frequency signals, I and Q |
| Converter | AD9251 | Two channels, 14 bits, 40 million samples per second |
| Digital | Colorlight i5 module, Lattice ECP5 FPGA | Control, filtering, Gigabit Ethernet |

![Phase noise and sweep error](images/15_oscillator.png)

*The phase noise is −89 dBc/Hz at 100 kHz and −103 dBc/Hz at 1 MHz. The sweep is settled before sampling starts.*

![Receiver filter](images/16_receiver_filter.png)

*The filter weakens near echoes, which are far stronger than distant ones, and removes the direct leakage.*

![Schematic of the oscillator](images/17_schematic_oscillator.png)

*One of the 34 KiCad sheets: the sweep oscillator. All sheets are in appendix A of the design document.*

**Three conditions must hold before the power amplifier gets its supply:** the FPGA allows it, the beam was switched within the last 47 ms, and the negative supply is present. This is done in hardware. If the scan stops for any reason, the transmitter goes off.

## The three boards

| | Channel test board | Array board | Core board |
|---|---|---|---|
| Use | Build this first | Built twice | One per radar |
| Size | 112 × 64 mm | 124 × 80 mm | 156 × 92 mm |
| Layers | 6 | 6 | 4 |
| Parts | 59 | 375 | 264 |
| Schematic, layout and comparison of both | 0 messages | 0 messages | 0 messages |

### Array board

![Array board, RF side](images/18_array_board_rf_side.png)

*RF side. Top: control connector, registers and drivers. Middle: 16 channels with their diodes. Bottom: divider and connector.*

![Array board, antenna side](images/19_array_board_antenna_side.png)

![Layers of the array board](images/20_layer_stack.png)

The antennas need a thick laminate, the circuits a thin one. The FR-4 between them carries only DC and control signals. All holes go through the whole board, so no blind or buried holes are needed.

![Copper layers of the array board](images/21_array_board_layers.png)

### Core board

![Core board from above](images/22_core_board.png)

![Copper layers of the core board](images/23_core_board_layers.png)

*The second layer is solid ground under the 26 GHz lines. The large area on the third layer carries 3.3 V to the arrays.*

### Channel test board

![Channel test board](images/24_channel_test_board.png)

*From left: one channel, one channel with its column, one column alone, and three calibration lines.*

This small board shows early whether the diodes, the feed pin and the field models agree with reality. The array board should wait for that result.

## Simulations of the finished boards

These models use the copper of the finished KiCad boards. They led to real changes.

### 26 GHz lines

![Oscillator splitter](images/25_oscillator_splitter.png)

Two unused resistor positions before the power amplifier reflected −14 dB. Moving them closer together brought this to −23 dB. Each output gets 3.6 dB less than the oscillator delivers, of which 3 dB is the split itself.

![Field strength in the splitter](images/26_field_strength_splitter.png)

*Field strength in the same part. The copper islands at the bottom are the ground ends of the unused resistors; they stay almost free of field.*

A lid 6 mm above these lines causes a resonance near 26 GHz. A lid at 2.5 mm does not.

### Leakage between the two arrays

![Isolation between the arrays](images/27_isolation.png)

The transmitter must not drown the receiver. With plain ground between the arrays the isolation is 42 dB straight ahead and 47 dB at 45°. An absorber strip 5 mm high raises it to 56 dB or more at the three angles that were calculated. The range figures use only 50 dB, because the housing and the window are not in this model.

### Heat and supply

![Temperature and supply drop](images/28_heat_and_supply.png)

In still air of 40 °C the board under the power amplifier reaches 103 °C. Such chips are usually rated to 85 °C. A thermal pad to the housing brings it to 65 °C, so the pad is required.

The 3.3 V supply first lost 62 mV on its way to the arrays. A copper area on an inner layer cut that to 13 mV.

### Switching

![Diode switching](images/29_diode_switching.png)

The diodes settle in less than 15 ns, even with the longest control line of the layout.

### A second solver

![Two solvers compared](images/30_two_solvers.png)

EMerge (finite elements) and openEMS (finite differences) work in different ways. For the antenna column they agree within about 0.15 GHz. For the oscillator splitter they agree within 0.1 dB.

## Safety and rules

![Power density in front of the array](images/31_safety_distance.png)

*Power density at full power with the beam held still, seen from above. The blue line marks 10 W/m², the limit for the public used in this project.*

The density falls below 10 W/m² at 0.5 m. A few centimetres from the array it reaches about 95 W/m². **Keep everyone at least 1 m from the front while the transmitter is on.** A scanning beam gives far less on average, but do not rely on that.

- **26 GHz is not a licence-free band in Europe.** Do not transmit outdoors without a permit. Use a cable with an attenuator, or a shielded room.
- **Radars with electronically steered antennas are export-controlled in the EU.** Sending a finished unit out of the EU needs a permit. Openly published designs are treated differently.

Section 3 of the design document gives the sources. It is not legal advice.

## From echoes to a picture

![Processing chain](images/32_processing.png)

A complete scan was simulated to test this chain. The scene has five targets, 70 random ground echoes and a wall, with the noise of the link budget and random hardware errors.

![Simulated scan](images/33_simulated_scan.png)

*The circles mark what the processing reported. All five targets were found within one range and speed cell and 0.4° of their true angle.*

## How far to trust the results

- Nothing has been measured. The models can share errors that only hardware will show.
- The microwave chip packages, the connectors and the housing are not in the field models.
- The phase shifters depend on the diodes. With 0.10 nH of pad inductance, twice the assumed value, the phase error grows from 3.0° to 7.1° rms. The channel test board must measure this.
- The tuning slope of the oscillator is shown only as a graph in its data sheet, so 400 MHz/V was assumed.
- A finer mesh still moves some results a little. For the antenna column this is about 0.1 to 0.2 GHz.
- Cooling by air is a standard value. Temperatures can be 10 °C off.
- The safety map adds simple patch patterns. The power it finds in a plane close to the array is 1.2 dB below the budget, so values near the board can be about 30% too low.
- Not simulated: the housing, one complete channel in the second solver, and noise from the switching converters.

## Before you order boards

| Open point | State now | What to do |
|---|---|---|
| Packages LC4 and LC3B (U201, U207, U302) | Land patterns estimated | Compare with the maker's drawings |
| 2.92 mm connector, 200-pin socket | Land patterns estimated | The same |
| 80 MHz oscillator (Y101) | No part number yet | Choose the part and check its pads |
| Pin lists of chips and FPGA module | Taken from data sheets, extracts and community documents | Check every pin against the full data sheet |
| Fabricator | Stack and tolerances proposed | Agree stack, holes and ±0.025 mm on the RF copper |

The housing must provide three things: a thermal pad under the power amplifier and the oscillator, an absorber strip between the arrays, and a cover 2.5 mm above the 26 GHz lines of the core board. [`fabrication/READ_ME_FIRST.txt`](fabrication/READ_ME_FIRST.txt) gives the details.

The main parts with a listed price cost about 750 USD. Four fifths of that are the 192 diodes. Boards, other chips, connectors and assembly are not priced yet.

## What is in this folder

| Folder | Content |
|---|---|
| [`docs/`](docs/) | [Detailed Design Document](docs/OpenPPARadar_Detailed_Design_Document_RevC1.pdf), 45 pages, with all schematics |
| [`kicad/`](kicad/) | KiCad projects `ppar_channel`, `ppar_array` and `ppar_core`, and the scripts that draw the schematics |
| [`fabrication/`](fabrication/) | For each board: Gerber and drill files, positions, parts list, 3D model (STEP), PDFs of schematics and layers, check reports. Also the FPGA pin list |
| [`images/`](images/) | The images on this page |
| [`svg/`](svg/) | The figures as vector drawings, and the scripts that draw them |
| [`pcb/`](pcb/) | Scripts for footprints, placement, routing and checks |
| [`em/`](em/) | 3D field models in EMerge and openEMS, with results |
| [`brd/`](brd/) | Supply drop, temperature and diode switching on the finished boards |
| [`calc/`](calc/) | Link budget, beams, whole-board calculation, simulated scene, safety distance |
| [`sim/`](sim/) | Oscillator loop and receiver filter |

## Open the project

**Read it:** start with the [Detailed Design Document](docs/OpenPPARadar_Detailed_Design_Document_RevC1.pdf).

**Open it in KiCad:** use KiCad 10 and open one of these files. Each project brings its own symbols, footprints and 3D bodies.

- `kicad/ppar_channel/ppar_channel.kicad_pro`
- `kicad/ppar_array/ppar_array.kicad_pro`
- `kicad/ppar_core/ppar_core.kicad_pro`

**View it without KiCad:** open the PDFs or the STEP files in `fabrication/`.

## Run the calculations again

The short calculations need Python 3 with `numpy` and `scipy`, and ngspice for the last one. They use the stored field results and run in seconds to minutes:

```sh
(cd calc && python3 system.py)       # link budget and range
(cd calc && python3 nearfield.py)    # power density in front of the array
(cd brd && python3 switch.py)        # diode switching, needs ngspice
```

The field models need EMerge 3.0 and, for the arrays and the cross-checks, openEMS. Run them in `em/`:

| Command | Solves |
|---|---|
| `python3 finals.py <chan, div, divodd, pin or col> <edge> <res> <points>` | Channel, divider, feed pin or column. Edge and res set the mesh |
| `python3 run_core.py fin` | Oscillator splitter of the core board |
| `python3 oe_full.py abs:b0` | Both arrays with the absorber strip, beam straight ahead. About 10 minutes |
| `python3 xspl.py` | Splitter in openEMS |

Allow 8 GB of memory. The models of the core board and of both arrays, and all scripts in `pcb/`, contain paths of the computer they ran on (`/home/claude/ppar` and `/opt/k10`). Change these first. **Running the board scripts overwrites changes made by hand in KiCad.**

## Next steps

![Work packages](images/34_work_packages.png)

| Stage | State |
|---|---|
| Design document, field models, schematics | Done |
| Layout of all three boards | Done; release after the open points above |
| Land patterns and pin lists against the data sheets | Next |
| Channel test board: build and measure | After that |
| Housing: RF lids, thermal pad, absorber, window | To do |
| FPGA logic and PC software | To do |
| Array boards, core board, calibration, field tests | After the channel board is measured |

## Licence

Copyright 2026, the OpenPPARadar authors.

This source describes open hardware and is licensed under the CERN Open Hardware Licence Version 2, Strongly Reciprocal (CERN-OHL-S-2.0). The full text is in [`LICENSE.txt`](LICENSE.txt). You may redistribute and modify this source and make products using it under the terms of that licence. In short: whoever passes on a changed version, or a product made from it, must also make the changed source available.

This source is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. See the licence for the conditions.

Source location: add the address of the public repository here before publishing.
