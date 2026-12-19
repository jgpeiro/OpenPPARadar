OpenPPARadar, boards of revision C: data for quotation and review only.
Do not order boards before the list at the end is done.

CHANNEL TEST BOARD  112 x 64 mm, stepped outline, 6 layers
ARRAY BOARD         124 x 80 mm, 6 layers, build two
CORE BOARD          156 x 92 mm, 4 layers

Stack of the channel and array boards, about 1.2 mm
  B.Cu   L1  antennas
             RO4003C 0.508 mm
  In4.Cu L2  ground
             bond ply 0.10 mm
  In3.Cu L3  control lines
             FR-4 core 0.10 mm
  In2.Cu L4  supply, control lines, ground
             bond ply 0.10 mm
  In1.Cu L5  ground
             RO4003C 0.203 mm
  F.Cu   L6  RF circuits and all parts
  The KiCad files count from the parts side, the design document from the antenna side.

Stack of the core board, about 1.6 mm
  F.Cu       RF lines and all parts
             RO4003C 0.203 mm
  In1.Cu     ground, no tracks
             FR-4, as needed for the total
  In2.Cu     supply, signals, ground
             FR-4 about 0.2 mm
  B.Cu       signals, supply, ground

Copper     18 um base, plated outside
Holes      all through the whole board, plated 0.20 mm and larger
Minimum    core: track 0.15, gap 0.125 mm. Array: track 0.125, gap 0.12 mm. RF copper gaps down to 0.10 mm
RF copper  tolerance +/- 0.025 mm
Finish     immersion silver, no nickel on the RF and antenna copper
Mask       open over the RF pockets and the antennas

Housing (found by simulation, see sections 5.4 and 9 of the design document)
  Thermal pad, 1 mm, 2.5 W/mK or better, under the power amplifier and the oscillator: core board x 8-56, y 55-74 mm
  Absorber strip, 16 mm wide and 5 mm high, between the two array boards
  Cover of the core board: 2.5 mm above the 26 GHz lines, or lined with absorber

Before ordering
  1. Check these land patterns against the maker's drawings. They are estimates:
     LC4 and LC3B ceramic packages (U201, U207, U302), 2.92 mm end launch, 200-pin socket.
  2. Choose the 80 MHz oscillator (Y101) by its part number and check its pads.
  3. Agree stack, holes and RF tolerance with the fabricator.
  4. Build and measure the channel test board first. The array board depends on its result.
