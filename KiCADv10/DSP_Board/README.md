# NeatAmp DSP board — ADAU1466 + XU316 (USB audio)

<p align="center">
  <img src="../../Pictures/DSP_V0.1_PCB_3D.png" width="420">
  <img src="../../Pictures/DSP_V0.1_PCB_TOP.png" width="330">
</p>
<p align="center"><em>DSP board V0.1, KiCad 3D render (left) and top view (right)</em></p>

A small 4-layer board stacked on the NeatAmp V1.3 main board. It carries:

- **ADAU1466** (Analog Devices SigmaDSP): EQ, crossover, volume, ASRC, S/PDIF receiver.
- **XU316-1024-QF60B** (XMOS xcore.ai): a **USB-C → I²S bridge** (USB Audio Class 2.0 device, no DAC on this
  board). It sends I²S to the ADAU1466.
- **S/PDIF in and out, each optical and coax** ([details](#spdif-input-and-output)): in = U6 PLR237/T10BK
  optical or CN7 RCA coax (selected by U15), out = U13 PLT237/T10WH optical and CN6 RCA coax. Both coax
  jacks are isolated by a pulse transformer (T1).

The ADAU1466 then sends I²S to the TAS3251 on the main board through CN3 → main CN8.

> Status (2026-12-22): **schematic and PCB complete.** Routed, DRC 0 errors / 0 unconnected, ERC 0 errors.
> What is left before ordering (silkscreen cleanup, DFM check, fab files) is in
> [Actions before ordering](#actions-before-ordering); bench tests are [D7](../../hw_review_DSP_board.md#d7).

Main project overview: [../../README.md](../../README.md). Design reasoning, open items and
bench tests for this board: **[DSP board hardware review](../../hw_review_DSP_board.md)** (items D1–D10).
The main-board side (CN6 power connector, 3.3 V budget) is in the main review,
[P2-10](../../hw_review_2026-11-06.md#p2-10).

---

## Contents

- [Signal flow](#signal-flow)
- [IC overview](#ic-overview)
- [Board](#board)
  - [GND pours](#gnd-pours)
- [Connectors](#connectors)
- [S/PDIF input and output](#spdif-input-and-output)
  - [ADAU1466 audio I/O limits](#adau1466-audio-io-limits)
- [Power](#power)
  - [Input voltage 5–13.2 V](#input-voltage-5132-v)
  - [XU316 1.8 V rail and reset](#xu316-18-v-rail-and-reset)
- [ADAU1466 boot, control and reset](#adau1466-boot-control-and-reset)
- [DSP split: ADAU1466 presets, XU316 room correction](#dsp-split-adau1466-presets-xu316-room-correction)
- [XU316 overview](#xu316-overview)
- [XU316 boot flash, crystal and JTAG](#xu316-boot-flash-crystal-and-jtag)
- [XU316: what the schematic still needs](#xu316-what-the-schematic-still-needs)
- [Programming the XU316](#programming-the-xu316)
- [USB audio to I2S firmware](#usb-audio-to-i2s-firmware)
- [Clocking between XU316 and ADAU1466](#clocking-between-xu316-and-adau1466)
- [Standalone operation (powered from USB-C)](#standalone-operation-powered-from-usb-c)
- [Ground loop and galvanic isolation](#ground-loop-and-galvanic-isolation)
- [Signal integrity and EMI review (2026-12-21)](#signal-integrity-and-emi-review-2026-12-21)
- [Open items](#open-items)

---

## Signal flow

```text
PC / phone ── USB-C (CN4) ──→ XU316 (USB Audio 2.0) ── I²S/TDM ──┐
                                                                 ├─→ ADAU1466 DSP ── I²S ── CN3 ──→ main CN8 ──→ TAS3251
Optical S/PDIF (U6 PLR237) ──┐                                   │        │
                             ├─ U15 select ── SPDIF_IN ──────────┘        └─ SPDIFOUT ─┬─→ U13 PLT237 optical out
Coax RCA CN7 ── T1 ── 75 Ω ──┘   (MP9)                                                 └─→ U14 ── T1 ── CN6 coax RCA out
ESP32-S3 (main board) ── I²C, DSP_RESET, DSP_SELFBOOT ── CN2 ──→ ADAU1466 (and later XU316 control)
```

## IC overview

All ICs on the board, grouped by function. Sheet = schematic sheet the part is on.

| Ref | Part | Package | LCSC | Sheet | Function on this board |
|---|---|---|---|---|---|
| **Processing** | | | | | |
| U4 | ADAU1466WBCPZ300 | LFCSP-72 | C654414 | DSP ADAU1466 | SigmaDSP: EQ, crossover, volume, ASRC, S/PDIF receiver/transmitter. I²S out to the TAS3251 (CN3) and to the second amp (CN8) |
| U5 | XU316-1024-QF60B-C24 | QFN-60 | C6617472 | USB Audio XU316 | XMOS xcore.ai: USB Audio Class 2.0 device, USB → I²S/TDM bridge into U4. Room-correction capable |
| **Memory and supervision** | | | | | |
| U7 | W25Q64JVSSIQ | SOIC-8 208 mil | C83140 | USB Audio XU316 | 64 Mbit QSPI boot flash for U5 (firmware) |
| U11 | M95M01-RMN6TP | SOIC-8 | C111166 | DSP ADAU1466 | 1 Mbit SPI EEPROM, U4 self-boot program and parameters (written by SigmaStudio through the DSP) |
| U9 | TPS3808G01 | SOT-23-6 | C130062 | USB Audio XU316 | Reset supervisor: holds U5 RST_N low until its rails are valid and on DSP_RESET |
| U12 | TPS3808G01 | SOT-23-6 | C130062 | DSP ADAU1466 | Reset supervisor: holds U4 RESET low until +1V2 > 1.12 V and on DSP_RESET |
| **Power** | | | | | |
| U1 | AP63203WU-7 | TSOT-26 | C780769 | Power DC | Buck, +VIN_SYS → 3.3 V (fixed), main logic rail |
| U2 | AP63201WU-7 | TSOT-26 | C2071044 | Power DC | Buck, +VIN_SYS → +1V2, U4 core (DVDD) |
| U3 | AP63201WU-7 | TSOT-26 | C2071044 | Power DC | Buck, +VIN_SYS → +0V9, U5 core (VDD, PLL via L3) |
| U8 | TLV75518PDBVR | SOT-23-5 | C2877863 | Power DC | LDO, 3.3 V → +1V8, U5 VDDIOB18 / USB_VDD18, JTAG VREF |
| U19 | TPS22918DBVR | SOT-23-6 | C131941 | USB Isolation | Load switch for standalone USB power: USB_5V_SA → D2 → +VIN_SYS with a ≈ 15 ms soft start (JP1 closed) |
| **USB and isolation** | | | | | |
| U10 | ISOUSB211DPR | SSOP-28 | C5772877 | USB Isolation | USB 2.0 Hi-Speed isolator between CN4 (PC, GND_USB) and U5 (GND): breaks the USB ground loop |
| U18 | USBLC6-2P6 | SOT-666 | C2827693 | USB Isolation | ESD protection of the CN4 D+/D− lines and VBUS, at the connector |
| **S/PDIF and I²S buffers** | | | | | |
| U6 | PLR237/T10BK | TOSLINK THT | C17427482 | DSP SPDIF | Optical S/PDIF receiver (input) |
| U13 | PLT237/T10WH | TOSLINK THT | C17296340 | DSP SPDIF | Optical S/PDIF transmitter (output) |
| U15 | SN74LVC1G3157DBVR | SOT-23-6 | C10426 | DSP SPDIF | SPDT switch: selects optical (U6) or coax (CN7) for the U4 S/PDIF receiver (SPDIF_SEL) |
| U14 | SN74LVC1G34DBVR | SOT-23-5 | C840096 | DSP SPDIF | Buffer driving the coax output network (T1 → CN6) from U4 SPDIFOUT |
| U16 | SN74LVC1G34DBVR | SOT-23-5 | C840096 | DSP I2S Out | MCLK buffer for CN3 (U4 CLKOUT → main TAS3251) |
| U17 | SN74LVC1G34DBVR | SOT-23-5 | C840096 | DSP I2S Out | MCLK2 buffer for CN8 (U4 CLKOUT → second amp) |
| U20–U23 | SN74LVC1G34DBVR | SOT-23-5 | C840096 | DSP I2S Out | CN9 buffers: MCLK (U5 pin 14), LRCK, SCLK, SDATA2 (U5 pin 32) from the XU316 to the cable. At CN9: U22/U23 left of it, U20/U21 side by side under its left half |

Other active and timing parts:

| Ref | Part | LCSC | Function |
|---|---|---|---|
| T1 | H1102NLT, 1:1 pulse transformer | C18584 | Isolates both coax S/PDIF jacks (TX → CN6, RX ← CN7) |
| Y1 | 24 MHz crystal, 3225 | C70590 | U5 system clock |
| Y2 | 12.288 MHz crystal, 3225 | C5380575 | U4 master clock (XTALIN/XTALOUT) |
| D1 | SMF5.0A TVS | C151296 | Surge clamp on USB VBUS after F1 (isolated side) |
| D2 | SS34 Schottky | C8678 | Diode-OR: USB standalone power (U19 out) → +VIN_SYS |
| D3 | SS34 Schottky | C8678 | Diode-OR / reverse protection: CN1 input → +VIN_SYS |

## Board

| | |
|---|---|
| Project | `NeatAmp_DSP.kicad_pro` (KiCad 10), seven top-level sheets feeding one PCB, all A4: `NeatAmp_DSP.kicad_sch` (overview), `DSP_ADAU1466.kicad_sch` (ADAU1466 core, boot EEPROM, reset, clock, CN2), `DSP_SPDIF.kicad_sch` (S/PDIF in/out), `DSP_I2S_Out.kicad_sch` (CN3/CN8 with MCLK buffers), `Power_DC.kicad_sch`, `USB_Audio_XU316.kicad_sch` (XU316, QSPI flash, crystal, reset, JTAG/xSCOPE CN5), `USB_Isolation.kicad_sch` (USB-C CN4, ISOUSB211 U10 and its caps). Rails (3.3V, +1V8, +1V2, +0V9, GND) are global power symbols; DSP_RESET, the XU_* lines, USB_D-/USB_D+/VBUS_DET, SPDIF_IN/OUT/SEL, U4_CLKOUT and the I2S output lines (LRCK/SCLK/SDIN, LRCK2/SCLK2/SDIN2) are global labels. Open the schematic through `NeatAmp_DSP.kicad_pro`, never a single sheet file (that annotates against one sheet only) |
| Stack-up | 4 layers, 1.6 mm, **1 oz** outer copper (0.5 oz inner), JLC rules 0.1 mm min track/space. The AP6320x datasheet suggests 2 oz outer; not needed at these loads, see [GND pours](#gnd-pours) |
| Outline | 71.3 × 124.3 mm (2026-12-05): top band x 61.7–133.0 / y 26.0–44.8, lower part x 61.7–111.4 down to the main board's bottom edge (y 150.4). Top-left and bottom-left corners R 4.572 mm, same as the main board. Cut-outs for main-board parts that must stay reachable or that are too tall, see [Outline cut-outs](#outline-cut-outs) |
| Mounting | 5 × M3 standoffs (15–20 mm) at main-board MH2/MH3/MH5/MH6/MH7 (DSP MH1/MH5/MH2/MH3/MH4). Same XY coordinates as `NeatAmp.kicad_pcb`. DSP MH1/MH2/MH3/MH5 are GND, MH4 has no net (it sits in the USB isolation gap), see [mounting holes on GND](#mounting-holes-to-gnd) |
| Assembly | Top side only. The bottom faces the main board, so no parts there |

The DSP outline is drawn on the main board's Dwgs.User layer for placement checks.

### GND pours

| Zone | Layer | Net | Area |
|---|---|---|---|
| `GND_PLANE` | In1.Cu | GND | Whole board, except a notch at the isolated USB side of U10 (x < 78.2 mm, y 73–94 mm; x < 79.8 mm alongside U10) |
| `GND_USB_PLANE` | In1.Cu | GND_USB | Isolated side only: CN4, L2, C13–C20, U10 pins 1–14 (x 61–76.2 mm, y 75–92 mm; x ≤ 74 mm under U10) |
| `GND_BUCK_U1`, `GND_BUCK_U2`, `GND_BUCK_U3` | F.Cu | GND | Rectangle around each buck and its parts: U1 x 95.5–111.4 / y 122–137, U2 x 78–94.5 / y 31.8–46.8, U3 x 95.2–109.6 / y 84.6–99.6 (U3, L8, C38/C48, C49–C52, R13/R14, C57). Passives connect with thermal reliefs (0.3 mm gap, 4 × 0.4 mm spokes) so the 0402 caps don't tombstone; the regulators' GND pin 4 (U1/U2/U3) is solid (pad override, reset by "Update footprints from library") so heat leaves the IC. VIN, SW, BST, FB and VOUT tracks run inside the pour; it refills around them |
| `GND_BUCK_U1_BOT`, `GND_BUCK_U2_BOT`, `GND_BUCK_U3_BOT` | B.Cu | GND | Same rectangles on the bottom, under the regulators (AP6320x layout rule 3). The via clusters stitch the F.Cu and B.Cu pours to In1 (U3: 11 GND vias) |
| `PWR_3V3` | In2.Cu | 3.3V | Whole board, same outline as `GND_PLANE`: no 3.3V under the isolated USB side of U10 |
| `PWR_USB_5V` | In2.Cu | USB_5V | Isolated side only, same outline as `GND_USB_PLANE` (x 61–79.55, y 75–92, notched to x 77.35 along U10). It stays 2 mm from `PWR_3V3` on all sides. Added 2026-12-12; vias at C13 (fed from L2 by a 0.4 mm track), U10 pins 1/5 (0.45 mm, under the body), U18 pin 5 (0.45 mm, under the body, between the D± flow-through lines) and JP1 pin 1 |
| `PWR_1V2` | In2.Cu | +1V2 | Island under U4 and its core caps C64–C72 (x 84–100, y 47–61.6), with a neck up to L7/C41/C42 (x 90.6–94.6, y 37.2–47). Priority 1, cuts into `PWR_3V3` |
| `PWR_0V9` | In2.Cu | +0V9 | Island under U5 and C79–C86 (x 88–98.6, y 72.6–83/87.5), down to L8 and C50–C52 (x 94.3–98.6, to y 95.4). Priority 1 |

- **In2 power planes:** F.Cu signals reference the solid In1 GND, so the In2 splits don't matter for them; keep fast signals on B.Cu from crossing an island edge. +1V8, ADAU_AVDD/PVDD, XU_PLL_AVDD and +VIN_SYS are routed as tracks. The 3.3V pins of U4/U5 that sit over an island reach `PWR_3V3` through a short track to a via outside the island. Until the vias are placed DRC reports the In2 zones as isolated copper (also the 3.3V and +0V9/+1V2 fragments between existing vias).
- **Isolation gap:** GND and GND_USB copper are ≥ 2 mm apart, and 5.8 mm apart under U10 (no plane crosses under the isolator). MH4 (65.6, 92.5) straddles the gap, so its pad must stay no-net (main MH7 too). Keep it that way when moving parts; U8 and C6 were moved up on 2026-12-11; U8's lowest pad now ends at y 73.0, 2 mm from the `GND_USB_PLANE` edge (y 75). The narrowest point is now C8's +1V8 pad, ~1.1 mm from that edge on the top layer (not GND copper).
- **Vias around U10 (2026-12-11):** U10 GND/GND_USB and 3.3V pins have 0.45/0.25 mm vias under the body at the inner pad ends (side 1 pins 3/9/10/12 → `GND_USB`; side 2 pins 17/19/20/26 → GND, 16/24/27/28 → `PWR_3V3`). The caps and U18/R44/R45/U19 have 0.6/0.3 mm vias next to their GND or 3.3V pad with a short stub. C22 and C25 have no room (U10 pads on one side, the D± corridor on the other): route C22 3.3V to pin 28 and the C22/C25 GND pads to pin 26. The CN4 GND pads (A1B12, B1A12), D1 pin 2 and JP2 pin 1 have 0.6/0.3 mm `GND_USB` vias. The A1B12 via sits right of the pad, so the A4B9 VBUS track leaves the pad at y 81.1 and turns up at x ≥ 71.3 toward F1 (or drops to B.Cu).
- **Buck vias (2026-12-11):** the GND pours of U1–U3 already have their via clusters. Output side: 3.3V vias into `PWR_3V3` at U1's C33, C34 and C37 (pin 1 sense); +1V2 at C41/C42 (U2) and +0V9 at C50–C52 (U3) go into their In2 islands (placed with U4/U5). `+VIN_SYS` has no plane: it runs as a 1 mm track from D3/C58 to C31 (U1), up the right edge (x 110.35) to C48 (U3); D2 joins it along y 100.9 above CN9. ~~Still to route: U2 (C39/C47).~~ Routed 2026-12-21.
- **Vias around U4 (2026-12-11):** 0.6/0.3 mm next to the cap pads, short stubs: +1V2 into `PWR_1V2` and GND at C64–C72 and the U2 output caps C41/C42; GND at C59–C63, C73–C76, C100; 3.3V into `PWR_3V3` at C59, C60, C63 (outside the island). C61 and C62 (3.3V, pins 38/56) sit inside the `PWR_1V2` island: route them to the 3.3V pins and on to a 3.3V via outside the island. A band x 82.85–84.25 left of U4 is kept free for the XU316 I²S lines to U4 pins 57–59.
- **U4 power wiring (2026-12-11):** all 14 perimeter GND pins go to the exposed pad with 0.2 mm stubs (pins 6/14/25/32 straight in, the corner pairs 72+1+3, 17+19, 36+37, 54+55 and 33→32 joined first). +1V2 pins 20/35/53/71 → C65/C67/C69/C71 (each paired with C64/C66/C68/C70, all with +1V2 vias). 3.3V: pin 2 → C59, pin 18 → C60 (both with vias outside the island), pin 56 → C62 → via at (83.6, 52.1), above the I²S entry; pin 38 → C61 → R17 → C100 → U15 pin 5, with a 0.45 mm via at (99.07, 46.5) just above the `PWR_1V2` edge. AVDD: L4 → C74 → via (81.77, 57.6) → B.Cu under U4 → via (91.6, 62.95) → C73 → pin 7. PVDD: pin 15 → C77, C75–C77–C78 joined, L5 → C76. New vias also at L4/L5 3.3V, C95 (3.3V, GND), U15 GND, Y2 GND and C104 GND. PVDD: see the Y2 bullet below (L5/C76 moved under the PLL group). PLL filter (2026-12-11): the PVDD row is now pin 15 → C77.1 → C75.1 only; C78 left the row so pin 16 can drop down at x 95.15–95.3 to C77.2. R15 (vertical, 95.0, 65.35) and C78 (vertical, 95.0, 67.3) sit below it as the series branch: PLLFILT → R15 → C78 → PVDD at L5/C76. The two PVDD halves (pin 15/C75/C77 and L5/C76/C78) are joined on B.Cu by a 0.4 mm track between two 0.45 mm vias, at (92.9, 62.6) left of C75 and at (96.36, 63.2) on the C76 feed. The R15/C78 loop runs ~4 mm through that B.Cu link back to pin 15. The I²S lines from R30–R32 should reach the band (x 82.85–84.25) through the free strip at y ≈ 63.5–66.
- **Vias around U5 (2026-12-11):** 0.6/0.3 mm (0.45/0.25 where tight) next to the cap pads, short stubs: GND for all U5 caps, +0V9 into `PWR_0V9` at C83, C85, C86 (the C84 and C81 vias were removed on 2026-12-14 to free the MCLK and QSPI_D0 escapes) and the U3 output caps C50–C52, 3.3V into `PWR_3V3` only at C91 (below the island). U5 sits inside the `PWR_0V9` island, so the other 3.3V caps (C87–C90, C101) as well as the +0V9 pads of C79/C80/C82/C56 and the GND pads of C90/C87/C10, have no room for a via: route the 3.3V caps to U5 pins 8/30/38/52 and C91, and tie the inner +0V9 bars (pads 61–64) to the adjacent +0V9 perimeter pins (4, 12, 19, 27, 34, 42, 49, 57) on F.Cu. U3 has its own F.Cu/B.Cu GND pour (`GND_BUCK_U3`, `GND_BUCK_U3_BOT`, see [GND pours](#gnd-pours)), laid out per AP6320x Figure 25. VIN, SW and VOUT are routed as short wide copper; the GND pours refill around them.
- **U5 power wiring (2026-12-11):** the four inner +0V9 bars (pads 61–64) are tied at the corners into a ring under the body and joined to the eight +0V9 perimeter pins with 0.2 mm stubs; the perimeter pins run out to C84, C79, C80 (→ C83), C82 (→ C85), C81, all with +0V9 vias into `PWR_0V9`. 3.3V: pin 8 → C89 → via above the island (y 72.0); pin 52 → C88 → the 3.3V via at C2 (99.5, 77.8); pin 38 → C87 → C101 → C91 → via (93.6, 88.22); pin 30 → C90 → 0.45 mm via in a notch of `PWR_0V9` (x 88–88.6, y 81.2–83). C87/C80 GND moved to the C56 and C101 GND vias to make room. PLL: L3 → C29 → pin 22; L3's +0V9 side drops through a 0.45 mm via left of L3 into a finger of `PWR_0V9` (x 83.95–88, y 76.1–77.4). +1V8: pin 17 → C9 → C7 → C8. Pins 26 and 31 have their own 0.45 mm +1V8 vias (C5 moved 0.21 mm left, C10 0.55 mm and C11 0.56 mm down to make room); a 0.3 mm B.Cu track joins the vias at C9–C7 (85.2, 73.36), pin 26/C5 (87.92, 78.45), pin 31/C10 (89.4, 82.3) and C11 (88.2, 87.56). U8 → C8 → C7 is done (see the U8 bullet). ~~Still open on +1V8: the runs to R4 and CN5 pin 1.~~ Routed 2026-12-21.
- **Y1 crystal placement (2026-12-11):** Y1 now sits directly above U5's XIN/XOUT corner, rotated 180° at (86.8, 68.5), and all its parts are packed around it. C3/C4 used to sit in the I²S entry at y ≈ 63–64 and are now gone from there. XOUT: pin 15 → up at x 89.4 → R2 (1 MΩ, horizontal at y 71.14, between Y1 and C9) → R3 (680 Ω, vertical at x 89.5) → C3 (vertical, above R3) → Y1 pad 1. XIN: pin 16 → up at x 88.7 between C9 and the XOUT track → R2 → C4 (left of Y1's bottom edge) → Y1 pad 3. All tracks are 0.2 mm on F.Cu and every loop stays under ~6 mm. The Y1 GND pads 2 and 4 are joined diagonally between the signal pads. GND vias: Y1 pad 2 (84.4, 67.65), C4 (83.95, 70.85), C3 (88.75, 66.45). The C9 GND via moved from (88.33, 72.4) to (86.55, 72.4) to free the XIN path. The R30–R32 refs are hidden and the Y1 ref is on the left, rotated.
- **U8 LDO (2026-12-11):** U8 is rotated 270° and moved to (78.6, 71.2), so its pads are ≥ 2 mm from `GND_USB_PLANE`. Before, the GND pin sat 0.2 mm from the plane edge. The IN/GND/EN pins now face up and OUT faces down-right. C6 (input cap) moved from (82.85, 76.1) to (81.9, 70.3), in line with pin 1. Pin 1 → C6, plus a 3.3V 0.45 mm via; pin 3 (EN) and pin 2 (GND) each have their own 0.45 mm via straight above. There are GND vias at C6 and at C8/C7 (C8 and C7 GND are now joined). Pin 5 → C8 → C7 → the +1V8 trunk.
- **Y2 crystal placement (2026-12-11, reworked):** Y2 sits at 0° at (102.36, 59.18), right of U4 pins 21/22. XTALIN: pin 21 → straight right at y 60.05 → Y2 pad 1 (bottom left); C104 sits horizontally below the crystal at (102.46, 61.53). XTALOUT: pin 22 → right at y 59.55, under pins 23–29, to x 100.25 → up along Y2's left edge → R41 (100 Ω, horizontal above the crystal at 101.6, 56.85) → C105 (vertical, 103.46, 56.42) → down to Y2 pad 3 (top right). This leaves a ~2.7 mm channel (x 97.3–100.0) for the CLKOUT, RESET and SPI lines from pins 23–29 to fan out right and up. A diagonal XTALOUT straight from pin 22 would block that channel. RESET still needs a B.Cu via because it crosses the XTAL lines on its way down to U12. The Y2 GND pads are joined diagonally, with GND vias at pad 2 (104.86, 60.03) and C105 (104.4, 56.9). The earlier moves that made room still apply:
  - The two +1V2 vias at C64/C65 became one 0.45 mm via right of C64 (99.75, 60.74).
  - C64 GND now goes to the C65 GND via.
  - C60 is flipped and moved 0.45 mm right, with new 3.3V/GND vias below it.
  - L5/C76 moved under the PLL group: C78 PVDD → down at x 96.36 → C76 (97.3, 65.6) → L5 (vertical at 96.35, 68.2) → 3.3V via. This also closes the old PVDD open item.
- **U11 SPI EEPROM (2026-12-11):** U11 moved up to (107.86, 51.02) and R16 to (108.16, 46.02). Pins 4 (GND) and 3 (W#, 3.3V) go to vias above the chip at y 47.02, and R16's 3.3V pad shares the pin 3 via. Pins 7 (HOLD#) and 8 (VCC) are joined, with a 3.3V via at (109.77, 51.92). C12 sits vertically below pins 7/8 at (108.16, 55.73), with a GND via at (107.21, 56.2). MOSI enters pin 5 from the left, and SCK reaches pin 6 from below-left at y ≈ 55, passing left of the C12 GND via. CS and MISO go up the left side of U11 to pins 1/2 and R16. The U11 ref sits on the body.
- **USB side 1 fixes (2026-12-12):**
  - **VBUS bridge:** the CN4 VBUS bridge (A4B9 ↔ B4A9) now runs on B.Cu, 0.4 mm, between two vias next to the pins. Before, it ran on F.Cu under the receptacle shell, with only solder mask in between.
  - **CDPENZ1:** U10 pin 13 (CDPENZ1, tied high to `ISO1_3V3`) joins pin 2 through two 0.45 mm vias at the inner pad ends and a B.Cu track at x 77.3. There's no F.Cu path past the D± lines and the vias under the body, and a capacitor can't stand in, because the pin is a logic input that needs a DC tie.
  - **Shield:** the shield network R50/C113 is added, see the CN4 pin table.
- **U9/U12 supervisors (2026-12-11):**
  - **U9 (XU316):** pin 6 (3.3V) → C92 plus a 3.3V via right of the pin at (110.5, 63.1). C92 has a GND via. Pin 2 (GND) goes to a 0.45 mm via under the body at (108.14, 64.05), so the left side stays free for DSP_RESET.
  - **U12 (ADAU):** C93 is flipped so its 3.3V pad sits right above pin 6 (pin 6 → C93 → 3.3V via at 105.58, 64.75). C93 has a GND via at (104.62, 64.75). Pin 2 (GND) → via (101.9, 68.0), shared with R20's GND pad.
  - **Pull-up/divider resistors:** R18 (RESET_N pull-up) has a 3.3V via below it and R6 a GND via. The R4/R5/R6/R18/R20 refs are hidden.
  - **Room left for DSP_RESET:** the U9 pin 3 → U12 pin 3 run can go down between U12 and R4 (x ≈ 106.4), then left under U12 at y ≈ 69.8.
- **1 oz outer copper is enough:** the highest buck current is ≈ 1 A (U3 worst case; U2 0.92 A hot worst case, U1 0.35 A). A 1 mm wide 1 oz outer trace carries ≈ 2 A at 10 °C rise (IPC-2221), and the SW/VIN/VOUT paths are only a few mm long. Each AP6320x dissipates ≈ 0.1–0.3 W; with the solid GND pin connection, the F.Cu/B.Cu pours and the via cluster into In1, that is a ≈ 10–30 °C rise. 2 oz outer copper only adds cost and raises JLC's minimum track/space well above the 0.1 mm used around U4 and U5.
- **Vias around U2 (2026-12-11):** the GND pads (U2 pin 4, C39/C47, R8/R10, C45) sit in the `GND_BUCK_U2` pour with its via cluster; +1V2 at C41/C42/C72/C68 goes into `PWR_1V2`. New: 3.3V via at R7 pin 1 (EN pull-up). No vias for the U2 FB divider (R9/C46/C45 +1V2 is outside the `PWR_1V2` island, route it as a track to the output caps) or for +VIN_SYS (no plane; routed to C39/C47/pin 3 on 2026-12-21).
- **Vias around CN9 (2026-12-11):** U20/U21 pin 3 (GND) and pin 5 (3.3V), C109 and C110 both pads, 0.6/0.3 mm (C110 GND 0.45/0.25) with short stubs. CN9 pin 1 (GND) is through-hole and reaches In1 directly.
- **U20/U21 row under CN9 (2026-12-14):** U21 moved up beside U20 (U20 (96.6, 108.4), U21 (100.68, 108.4), both −90°, outputs up toward CN9, inputs on pin 2 facing down). R46 stands vertically between them (98.62, 107.8) and R47 sits right of U21 (103.15, 107.3), each with a short F.Cu run to CN9 pins 3/4. The row is limited by the CN5 courtyard (x ≥ 102.2) on the right and the C4 hole on the left. Inputs: a 0.6/0.3 via under each pin 2 (XU_MCLK at (96.4, 110.75), XU_LRCLK at (100.6, 110.65)), to be fed on B.Cu from the left path. The XU_LRCLK via stays left of the In2 +1V8 track at x 101.13–101.43. U21 pin 5 → 3.3V via (100.45, 106.25), pin 3 → GND via (102.3, 110.6). C110 (99.2, 111.6) decouples through its own vias to the In2 3.3V and In1 GND planes (no room for it at the pin). C109 has its own GND via (94.45, 109.7), so the old GND run along y 110.3 is gone.
- <a id="cn9-input-routing-2026-12-14"></a>**CN9 input routing (2026-12-14):** the four buffer inputs run on B.Cu down the middle of the board, left of the +0V9 buck pour, in parallel lanes (routed with a grid router, then DRC-checked):
  - `XU_BCLK`: via (91.5, 68.2) at R30 pad 2 → B.Cu → via (87.5, 106.4) → U22 pin 2. 41.7 mm, 2 vias.
  - `XU_LRCLK`: via (93.1, 68.4) at R31 pad 2 → B.Cu → U21 input via (100.6, 110.65). 46.3 mm, 1 via.
  - `XU_MCLK`: U5 pin 14 → 0.45/0.25 via (89.7, 73.65) → B.Cu → U20 input via (96.4, 110.75). 46.9 mm.
  - `XU_SDATA2`: U5 pin 32 → 0.45/0.25 via (89.65, 82.35) → B.Cu, one 1.2 mm F.Cu hop at y 87.4 to cross `XU_BCLK` → via (90.8, 106.4) → U23 pin 2. 27.5 mm.
  - B.Cu references the In2 power layer, so these lanes cross the edge of the `PWR_0V9` island under U5; acceptable at I²S clock rates, but keep it in mind if CN9 ever shows clock noise.
  - The BCLK/LRCLK branches stay on the copper even when CN9 isn't used (≈ 40 mm unterminated stubs on the ADAU1466 clock inputs, behind the 22 Ω at R30/R31). If BCLK at U4 shows ringing, add 0 Ω/22 Ω links at the branch start (DNP without CN9).
- **XU316 → ADAU1466 I²S (2026-12-14):** R30/R31/R32 → U4 pins 57/58/59. The band left of U4 that was kept free now also carries the R27 → U15 track, so the lines can't stay on F.Cu all the way:
  - `XU_BCLK`: via (91.9, 67.9) next to R30 (shared with the CN9 branch, which now starts there) → B.Cu diagonally under U4's bottom-left corner → via (85.8, 53.9) → pin 57. ≈ 20 mm.
  - `XU_LRCLK`: via (91.9, 67.1) next to R31 → B.Cu → via (83.7, 56.7) → F.Cu → pin 58. ≈ 21 mm.
  - `XU_SDATA`: F.Cu from R32, a short B.Cu dip (vias (89.6, 64.8)/(87.2, 64.0)) under the U15 tracks at y ≈ 64.5, then F.Cu up the left of U4 → pin 59. ≈ 23 mm.
- **ADAU1466 → CN3/CN8 and MCLK (2026-12-14):**
  - `U4_CLKOUT`: U4 pin 23 → F.Cu up the right of U4 → U17 pin 2 (joins the existing U17 → U16 run). 26 mm, no vias.
  - CN3 (main amp): `LRCK` 40 mm and `SCLK` 42 mm on F.Cu, each with a short B.Cu hop under the CLKOUT track at U17. `SDIN` 53 mm, 2 vias (rerouted 2026-12-22): F.Cu from RN1 → via (100.11, 41.81) → B.Cu, 7.8 mm, under the U17/CLKOUT area → via (106.87, 39.57) → F.Cu along y 42.36, then up at x 131 to CN3 pin 6. It no longer crosses CN8 pins 3/4 or runs between CN8 pins 4/5.
  - CN8 (second amp): `LRCK2`/`SCLK2`/`SDIN2` drop to B.Cu at vias next to RN1/RN2 and run diagonally to the CN8 pins (THT, no second via), 27–34 mm. They cross the edge of the In2 `PWR_1V2` island near RN1/RN2.
  - Removed the +0V9 stub (90.53 → 90.8, 73.36) inside C84 pad 1: it sat 0.03 mm from `XU_BCLK_U5` (left over from the escape rework).
- **QSPI flash U5 → U7 (2026-12-14):** all six lines are 0.2 mm, routed with the grid router. It tried every routing order and kept the shortest one in which all six lines fit. Total ≈ 72 mm, 6 vias. DRC shows no new violations.
  - `QSPI_D0`: pin 59 → F.Cu right and up → U7 pin 5. 5.7 mm.
  - `QSPI_D3`: pin 2 → F.Cu above the U5 pins → U7 pin 7. 11.9 mm.
  - `QSPI_CS`: pin 3 → F.Cu around the bottom of U7 past R1 (pull-up) → U7 pin 1. 17.0 mm, no vias.
  - `QSPI_D2`: pin 60 → F.Cu, B.Cu hop via (97.9, 73.0)/(99.5, 71.4), then over the top of U7 → pin 3. 14.8 mm.
  - `QSPI_CLK`: pin 5 → via (94.8, 72.3) → B.Cu → via (98.3, 74.4) → U7 pin 6. 9.3 mm.
  - `QSPI_D1`: pin 1 → via (96.5, 73.6) → B.Cu under U7 → via (105.2, 75.0) → U7 pin 2. 13.8 mm.
  - Removed C81's +0V9 via (96.64, 75.67) and its stub: they boxed in pin 59, leaving D0 no way out. C81 still sits on pin 57, which connects to the +0V9 bar (pad 64), and the island keeps its other +0V9 vias (e.g. (95.73, 82.44) and (96.64, 81.53)).
- **Escape rework for the CN9 inputs (2026-12-14, replaces hand routing):**
  - `XU_BCLK_U5` now runs straight up from U5 pin 13 at x 90.2 to y 71.3, then 45° to R30 pad 1; the old route crossed over pin 14. C84's +0V9 via at (90.02, 72.85) is removed to make room for the MCLK via: C84 still sits on pin 12, which ties into the +0V9 ring under U5.
  - The +1V8 via below pin 31 moved from (89.4, 82.3) to (88.95, 82.35) to make room for the SDATA2 via; pin 31 → via → C10 is redrawn on F.Cu.
- **Power tracks moved from B.Cu to In2 (2026-12-14):** `+1V8` (whole B.Cu run, 0.3 mm), `ADAU_AVDD` and `ADAU_PVDD` (0.4 mm) are now In2 tracks inside the power pours, which keeps B.Cu free for signals. The +1V8 segment at L3 runs at x 83.6 / y 78.3, left of and below the L3 +0V9 via (84.3, 76.1); at x 85.3 it cut that via off the `PWR_0V9` island. The USB-side B.Cu nets (USB_SHIELD, ISO1_3V3, USB_VBUS) stay on B.Cu (isolated side).
- **Signal routing (2026-12-19), `tools/grid_route.py`:** the open signal nets were routed with the grid router (F.Cu/B.Cu only, existing copper kept). The isolation gap was blocked: no copper at x < 81.85 for y 72.7–94.3, or at x < 83.45 alongside U10. Freerouting (`tools/freeroute_nets.py`) was tried first. It left the XU316 nets unrouted after 26 min and ran BUCK_EN 113 mm, so its result was not used.
  - **ADAU1466 side** (0.2 mm, 0.6/0.3 mm vias):
    - self-boot SPI U4 → U11 (`ADAU_SB_*`): 11–20 mm, 2 vias each;
    - `ADAU_RESET_N` 12 mm;
    - `SPDIF_SEL` 9 mm;
    - `DSP_SDA`/`DSP_SCL` from CN2: 33 mm each;
    - `DSP_RESET` 56 mm;
    - `DSP_SELFBOOT`: CN2 → R17 on B.Cu, then R17 → U4 pin 34 on F.Cu (7 mm).
      C67's +1V2 via (98.06, 53.70) and its stub were removed to free pin 34. C67 pad 1 still joins C66 pad 1 and its via (99.03, 53.70) through the 0.4 mm track.
  - **XU316 JTAG → CN5** (0.15 mm, 0.45/0.25 mm vias):
    - `XU_TDI`, `XU_TDO`, `XU_TMS` and `XU_TCK` run down the corridor between U10 and the U3 buck, past T1/U19 and the CN9 buffers: 49–60 mm, 3 vias each. Only four lines fit there.
    - `XU_RST_N` leaves pin 21 over the top of U5 to the reset supervisor. From there it runs down the right edge on B.Cu to CN5 pin 10. JTAG and reset are slow, so the length doesn't matter.
  - **Fan-out at U5's left side** (pins 18–24), needed for the JTAG routing:
    - The +1V8 via at pin 26 moved from (87.92, 78.45) to (87.25, 79.45), below C5. Pin 26 → via → C5 is redrawn on F.Cu. The In2 +1V8 run goes (83.6, 78.3) → (86.1, 78.3) → via → (88.3, 80.5) → (88.75, 80.5).
    - The `XU_MCLK` B.Cu leg no longer crosses under the pins diagonally. It runs straight down at x 89.7 to y 80.2, then at 45° to its old lane at x 87.8.
    - Five 0.45/0.25 mm fan-out vias: TDI (87.85, 76.05), TDO (87.72, 76.60), RST_N (88.00, 77.15), TMS (87.95, 78.10), TCK (87.92, 78.72).
    - They need the **0.10 mm clearance rule** in `NeatAmp_DSP.kicad_dru` (JTAG and xLink nets only; JLC 1 oz min is 0.09 mm).
    - The `PWR_0V9` finger to the L3 via (84.3, 76.1) used to join the island at y 76.1–77.1, where the vias now are. The finger is widened up to y 73.9 (block x 83.95–88.0), so it joins the island above the via row.
  - **Presets and VBUS_DET (2026-12-19), pins moved** (schematic, PCB and firmware):
    - `XU_PRESET1` moved from U5 pin 11 (X1D09, boxed in by C84, LRCLK_U5 and the +0V9 stub) to **pin 7 (X0D11)**; `VBUS_DET` moved from pin 7 to **pin 44 (X0D37)**. Pin 11 is now a free GPIO (no-connect flag): VBUS_DET freed pin 7, so PRESET1 no longer needs pin 11. Both presets and VBUS_DET are now on tile 0.
    - On the ADAU1466 the presets moved from MP6/MP7 (pins 45/46, on U4's far north edge) to **MP12/MP13 (pins 66/69, LRCLK_IN2/3)** on its west side, which faces U5. MP6/MP7 have no-connect flags.
    - **R21/R22 (100 k pull-downs) removed:** the LRCLK_IN2/3 pins have internal pull-downs that are on at reset (`LRCLK_INx_PIN` 0xF78A/0xF78B, bit 4 `LRCLK_IN_PULL`, reset 0x18; about 14 µA), so the presets read 00 while the XU316 boots. Don't disable that bit in the SigmaStudio project.
    - Routing (`tools/grid_route.py`, 0.15 mm, 0.45/0.25 vias, 0.10 mm rule): `XU_PRESET0` 24 mm and `XU_PRESET1` 26 mm, 2 vias each. One PRESET0 via (88.69, 58.0) sits under U4's body between the west pins and the exposed pad (tented/plugged, not in a pad).
    - `VBUS_DET` 42 mm, 8 vias, the long way: U10 pin 23 is boxed in by pin 24 (3.3V), the USB D± pair, the JTAG B.Cu bundle (x 85.4–86.7) and `COAX_TX_AC` (x 84.78). It leaves through a via at the pad's west end (83.47, 83.12), runs south on B.Cu at x 83.94, crosses the JTAG bundle on F.Cu at y 95–99 and comes back up at x 91.54 to a via under U5's bottom-right corner (94.75, 80.55) next to pin 44. Ripping up JTAG to make room didn't work (only 1 of 4 JTAG nets fitted afterwards).
    - Pin-12 `+0V9` stub to C84 straightened to x 90.6 (it was 0.108 mm from `XU_BCLK_U5`).
  - **Finished 2026-12-21** (commit 2dca189, "finish routing"); these were open until then:
    - ~~**xLink (xSCOPE, CN5 pins 12–18):** `XU_XL_DN0` (pin 35) and `XU_XL0_OUT1` (pin 37) are boxed in by R28, C79, C56, C87, the GND via (92.06, 84.45) and the 0.4 mm GND track under C56. `XU_XL_DN1` gets out but finds the JTAG corridor full. `XU_XL_UP0/UP1` would route but were left open until DN0/DN1 have a path.~~
    - ~~**`BUCK_EN`** (U2 ↔ U3) and **`+VIN_SYS` to U2** (C39/C47): both ends sit inside the buck GND pours, about 80 mm apart.~~
    - ~~The 3.3V/GND stubs at U14/C95 and the 3.3V of U5 pins 30/38 (C87), the +1V8/+0V9 sense resistors R4/R5, and the +1V2 link (88.15, 51.85) → via (85.73, 60.14).~~

### Net classes and track widths

Defined in `NeatAmp_DSP.kicad_pro` (Board Setup → Net Classes), sized for the JLC 4-layer 1 oz / 0.5 oz / 0.5 oz / 1 oz stack-up. JLC's 4-layer minimum is 0.09 mm track/space and a 0.2 mm via drill. The project stays above that: 0.1 mm min track, 0.15 mm class clearance, 0.45/0.25 mm smallest via. All signal and power tracks are on the 1 oz outer layers; In1/In2 carry only planes.

| Class | Track | Clearance | Via | Nets |
|---|---|---|---|---|
| Default | 0.2 mm | 0.15 mm | 0.6/0.3 | all signals (I²S, I²C, QSPI, JTAG, FB, …) |
| USB | 0.254 mm, diff pair 0.254/0.2 | 0.15 mm | 0.6/0.3 | `USB_D+`/`USB_D-`, `USB_C_D+`/`USB_C_D-` (renamed 2026-12-12 from …_DP/…_DM: KiCad only treats nets ending in +/− or P/N as a differential pair, so they can now be routed with Route → Differential Pair). The runs are a few mm; check the pair against the JLC impedance calculator (JLC04161H-7628) for 90 Ω if they get longer |
| SPDIF | 0.5 mm | 0.15 mm | 0.6/0.3 | SPDIF_RX/TX_HOT/SH, COAX_* (T1 and RCA side) |
| Power | 0.4 mm (≈ 1 A at 10 °C rise, 1 oz outer) | 0.15 mm | 0.6/0.3 | GND, GND_USB, 3.3V, +1V8, +1V2, +0V9, USB_5V/_SA, USB_VBUS, ISO*, ADAU_AVDD/PVDD, XU_PLL_AVDD, OPT_TX_VCC, U6 VCC, buck BST |
| PowerIn | 1.0 mm (≈ 2 A) | 0.15 mm | 0.8/0.4 | +VIN_SYS, CN1 → D3, D2 anode, buck SW nodes |

Preset widths: 0.2 / 0.254 / 0.3 / 0.4 / 0.5 / 1.0 / 2.0 mm. Preset vias: 0.45/0.25, 0.6/0.3, 0.8/0.4 mm.

Existing tracks were set to their class width on 2026-12-11. Exceptions: Power feeds that were wider (GND CN1 → C58, U3 output +0V9) are 1.0 mm. A few short segments stay narrower where the class width would break clearance at fine-pitch pins: a few Power segments at 0.254–0.381 mm (U10 pin 18, U19 pins, USB_5V_SA), PowerIn necks of 0.254–0.6 mm at the U3 and U19 pins, and the Net-(D2-A) run from C108 to the D2 anode at 0.254 mm (≤ 0.5 A from USB, fine). Necks at fine-pitch pins (0.3 mm into U4/U5/U10 pads) are fine; the class width is the default for new routing, not a DRC minimum.

### Outline cut-outs

The lower part now covers the main board down to its bottom edge, so it has three openings
(main-board coordinates, the DSP board uses the same XY):

| Cut-out | Main-board part | Size | Why |
|---|---|---|---|
| Round hole Ø 20 mm, centre (89.606, 117.828) | C4, 2200 µF / 63 V, Ø 18 × 40 mm | 1 mm radial clearance | The can is taller than the 15–20 mm standoffs, it passes through the DSP board |
| Notch open to the left edge, x 61.7–74.0, y 127.8–142.2 | SW1 reset, SW2 user button (PTS645) | 12.3 × 14.4 mm | Buttons stay reachable with the DSP board fitted |
| Notch open to the bottom edge, x 77.0–89.4, y 137.5–150.4 | CN1 power screw terminal (MKDS3, 36 V in) | 12.4 × 12.9 mm | Screwdriver and wire access to CN1 |

- **MH5** (new, 2026-12-05) sits on main MH3 at (65.702, 146.277), in the new bottom-left corner. The 7 mm
  pad keeps ≈ 0.5 mm to the left and bottom edges and ≈ 0.6 mm to the SW notch.
- Main CN7 (the DSP control connector) is now fully under the DSP board. The XH plug still fits with
  15–20 mm standoffs, as before. Check the clearance to the XH plug on the first assembly.
- The S/PDIF panel parts U13, CN6 and CN7 sit on the **top edge** (x 69.7–101.1), between MH1 and MH2. CN6/CN7
  are above main U6 (ESP32-S3 module, ≈ 3.2 mm tall); their THT leads stick out ≈ 3 mm below the DSP board,
  which leaves ≈ 9 mm with 15 mm standoffs. T1 sits next to CN7 (x 104.9–112.1), above main CN9/CN10/CN5.
- Size for JLC: 71.3 × 124.3 mm. Under the main board's D2/U8/U9/Q1/F1 there are only low SMD parts.

## Connectors

CN1–CN3 and CN8 are JST XH, wired with straight cables (pin 1 → pin 1).

| DSP | Main board | Pins |
|---|---|---|
| CN1, XH 4-pin | CN6 | 1–2 +VIN (main **+13.2V**, ≈ 0.15 A typ / 0.25 A max), 3–4 GND. The board accepts 5–13.2 V ([why 13.2 V](#input-voltage-5132-v)) |
| CN2, XH 6-pin | CN7 | 1 GND, 2 main 3.3V (**not used here**), 3 DSP_RESET, 4 SDA, 5 SCL, 6 DSP_SELFBOOT |
| CN3, XH 6-pin | CN8 | 1 GND, 2 main +5V (**not connected here**), 3 MCLK, 4 LRCK, 5 SCLK, 6 SDIN (DSP → TAS3251). ADAU1466 OUT0 (pins 39/40/41), 47 Ω RN1 A–C (4×0402 array, C55183), MCLK = CLKOUT via U16 + R39 (47 Ω) |
| CN8, XH 6-pin | second NeatAmp CN8 | I²S out 2, same pinout and cable as CN3: 1 GND, 2 NC, 3 MCLK2, 4 LRCK2, 5 SCLK2, 6 SDIN2. ADAU1466 OUT1 (pins 42/43/44), 47 Ω RN1 D + RN2 A–B (RN2 C–D spare), MCLK2 = CLKOUT via U17 + R40 (47 Ω). Top edge, next to MH2 |
| CN9, XH 6-pin | amp CN8 (minimal build) | I²S straight from the XU316, same pinout as CN3/CN8: 1 GND, 2 NC, 3 MCLK (APLLOUT pin 14), 4 LRCK, 5 SCLK (shared with the XU316 → U4 lines), 6 SDIN = XU_SDATA2 (pin 32). Each line through an LVC1G34 buffer (U20–U23) + 47 Ω (R46–R49), placed at CN9 (no room at U5). For an amp without the ADAU1466, or a second stereo pair. Right side, next to CN5 (planned) |
| CN4, USB-C | — | XU316 USB (TYPE-C-31-M-12, C165948, same part and hand-edited footprint as main CN14) |
| CN5, 2×10 1.27 mm | — | XU316 xSYS2 (JTAG + xSCOPE) for the XTAG4 debugger, [cable](#debug-cable) |
| U6, TOSLINK receiver | — | Optical S/PDIF in (PLR237/T10BK, C17427482), left edge |
| U13, TOSLINK transmitter | — | Optical S/PDIF out (PLT237/T10WH, C17296340), top edge |
| CN6, RCA | — | Coax S/PDIF out (BOOMELE AV-5, C18080), top edge |
| CN7, RCA | — | Coax S/PDIF in (BOOMELE AV-5, C18080), top edge |

U6 and CN4 are on the left edge (main board's left edge too). The S/PDIF out/in parts U13, CN6 and CN7 are on the
top edge (main board's top edge too), with the RCA barrels and the optical port through the panel.

⚠️ CN2 and CN3 are both 6-pin XH. On the main board CN8 pin 2 is +5V, so a swapped cable
would put 5 V where 3.3 V is expected. That is why CN2 pin 2 and CN3 pin 2 are left
unconnected on this board (review A26). Label the cables anyway.

**Back-powering:** while the main board's PVDD is off, this board is unpowered (CN1 comes
from main +13.2V). The ESP32 firmware must then keep I²S, DSP_RESET and DSP_SELFBOOT low or
high-Z, or it feeds the chips through their I/O protection diodes.

## S/PDIF input and output

Added 2026-12-05; since 2026-12-08 on its own **DSP SPDIF** sheet (R23 stays at U4 on the DSP ADAU1466 sheet). The ADAU1466 has one S/PDIF receiver
(SPDIFIN, pin 4) and one transmitter (SPDIFOUT, pin 5). Each gets an optical and a coax connector.

```text
OUT:  U4 SPDIFOUT ─ R23 22 Ω ─┬─→ U13 PLT237/T10WH (optical, TOSLINK)
                              └─→ U14 74LVC1G34 ─ R24 240 Ω ─┬─ C96 100 nF ─ T1 1-3 ║ 16-14 ─ CN6 RCA
                                                  R25 100 Ω ─┘ (to GND)
IN:   CN7 RCA ─ T1 11-9 ║ 6-8 ─ R26 75 Ω (to GND) ─ C99 100 nF ─ U15 B2 ┐
      U6 PLR237/T10BK (optical) ──────────────────────────────── U15 B1 ┴─ U15 A ─→ U4 SPDIFIN
      U15 S = SPDIF_SEL = U4 MP9, R27 10 kΩ pull-down: low = optical, high = coax
```

| Ref | Part | LCSC | Function |
|---|---|---|---|
| U13 | Everlight **PLT237/T10WH**, TOSLINK transmitter, 25 Mb/s NRZ, 2.7–5 V | C17296340 | Optical out. Pins 4/5 (shell/fixing) to GND |
| L9, C94 | 47 µH (as L1) + 100 nF | C83420, C307331 | U13 VCC filter, C94 right at the module pins (same as U6 L1/C1) |
| R23 | 22 Ω 0402 | C25092 | Series R at U4 pin 5, damps the edge into U13 and U14 |
| U14 | TI **SN74LVC1G34DBVR** buffer, SOT-23-5 | C840096 | Drives the coax network (≈ 7 mA), so SPDIFOUT only sees two CMOS inputs |
| R24 / R25 | 240 Ω / 100 Ω 1 % 0603 | C23350 / C22775 | Source R = 240 ‖ 100 = **71 Ω** (75 Ω ± 5 %), 3.3 V × 100/340 = 0.97 V open → **0.50 Vpp into 75 Ω** (IEC 60958-3: 0.5 V ± 20 %) |
| C96 | 100 nF 0402 | C307331 | DC block, so no DC flows through the transformer |
| T1 | Pulse **H1102NLT**, 1:1 10/100BASE-T magnetics, 1.5 kVrms, SOIC-16 | C18584 | TX channel (1-2-3 ↔ 16-15-14) = coax out, RX channel (6-7-8 ↔ 11-10-9) = coax in. Centre taps open |
| CN6 / CN7 | BOOMELE **AV-5** RCA jack, right angle, THT | C18080 | Coax out / in. Footprint `NeatAmp_custom:RCA_AV-5_Pin1Center` (pad 1 = centre pin, pad 2 = shell) |
| C97 / C98 | 10 nF 0402 | C5137480 | RCA shell to GND, for RF only |
| R26 | 75 Ω 1 % 0603 | C4275 | Coax in termination (T1 is 1:1, so 75 Ω on either side) |
| C99 | 100 nF 0402 | C307331 | AC coupling into U15 / SPDIFIN |
| U15 | TI **SN74LVC1G3157DBVR** SPDT analog switch, SOT-23-6 | C10426 | Selects optical (B1) or coax (B2) for the single S/PDIF receiver |
| R27, C95, C100 | 10 kΩ, 100 nF, 100 nF | C25804, C307331 | SPDIF_SEL pull-down, U14 / U15 decoupling |

How it works:

- **Coax in needs no slicer.** SPDIFIN is a comparator centred at IOVDD/2 (self-biased) that needs only
  **≥ 200 mVpp** with an AC coupling cap (datasheet p. 74). C99 does the coupling and level shift, so the
  0.5 Vpp coax signal goes through U15 straight into the pin.
- **Optical in stays DC-coupled** through U15 (U6 swings 0–3.3 V around the IOVDD/2 threshold), as before.
  The datasheet asks for an AC coupling cap on SPDIFIN in general: if the optical input misbehaves, add
  100 nF between U15 A and U4 pin 4 (it then serves both inputs).
- **Selection:** `SPDIF_SEL` comes from U4 **MP9** (set as GPIO output in SigmaStudio, or written over I²C by
  the ESP32). R27 keeps it low, so the optical input works out of reset and while the DSP is unprogrammed.
- **Ground loop:** both RCA shells are only connected to T1's cable-side windings. They float with respect
  to the board GND (T1 1.5 kVrms) except through C97/C98 (10 nF, RF only). So a coax cable to another
  device closes **no DC or mains-frequency loop**, the same as TOSLINK. The H1102NLT is LAN magnetics
  (350 µH OCL, built-in common-mode chokes). At 75 Ω its low-frequency corner is ≈ 34 kHz, far below
  S/PDIF's ≥ 1.4 MHz content. No dedicated S/PDIF transformer (Murata DA101C etc.) was stocked at LCSC.
- **Power and heat:** the additions draw ≈ 50 mW from 3.3V (≈ 15 mA): U13 ≈ 10 mA (≈ 33 mW), and the coax
  driver ≈ 16 mW, mostly in R24/R25. They see a 340 Ω DC path while U14 is high, which is 50 % of the time
  with S/PDIF. R26 dissipates ≈ 1 mW of the incoming signal; U14 and U15 dissipate < 2 mW. That is ≈ 2–3 % of
  the board's ≈ 2 W, so it causes no noticeable heating. R24 (≈ 11 mW) uses about 11 % of an 0603's rating.
- **Idle state of SPDIFOUT:** with the transmitter disabled (SPDIF_TX_EN = 0) the ADAU1466 still sends
  zero data, so U13/U14 keep toggling. The pin is "internally biased to IOVDD/2" when unused. To avoid a
  mid-rail level on U13/U14's inputs, set **SPDIF_TX_PIN (0xF798) bit 4 SPDIF_TX_PULL = 1** (internal
  pull-down) in the DSP program. To save the ≈ 50 mW when S/PDIF out isn't needed, power the transmitter
  down (POWER_ENABLE1 0xF051 bit 2 = 0) with the pull-down on.
- **Layout:** keep U4 pin 5 → R23 → U13/U14 short. Route COAX_TX / COAX_RX and the RCA nets as 75 Ω-ish short
  traces over GND. Keep GND copper away from the cable side of T1 (pins 9–16) and the RCA shells,
  except at C97/C98.

### ADAU1466 audio I/O limits

From `Datasheets/adau1462-1466.pdf` (Rev. C):

| Interface | Limit |
|---|---|
| S/PDIF transmitter / receiver | **18–192 kHz**, 2 channels, 16/20/24-bit words. Consumer format (IEC 60958-3), **not AES3** (Table 10, p. 74) |
| S/PDIF receiver input | Comparator at IOVDD/2, ≥ 200 mVpp, AC coupled; jitter tolerance 0.25 UI p-p above 8 kHz |
| Serial ports (I²S/TDM) | 4 in + 4 out, up to **48 channels of 32-bit I/O at up to 192 kHz**; fS 6–192 kHz, **BCLK ≤ 24.576 MHz** (Table 8). E.g. TDM4 at 192 kHz, TDM8 at 96 kHz, TDM16 at 48 kHz (32-bit slots) |
| ASRCs | 8 stereo (16 channels), ratio 1:8 to 7.75:1, 139 dB dynamic range |
| DSP core | 294.912 MHz, 6144 instructions per sample at 48 kHz (1536 at 192 kHz) |

- **Highest S/PDIF rate is 192 kHz / 24 bit stereo.** On the wire that is 12.288 Mb/s, biphase-mark coded
  to 24.576 Mbaud (shortest pulse 40.7 ns).
- **The optical parts set the practical limit:** U6 and U13 are rated **25 Mb/s NRZ**, so 192 kHz is
  inside the spec but with almost no margin (U6 pulse-width distortion ±25 ns). 96 kHz has 2× margin.
  For reliable 192 kHz between boxes, use the coax link.
- **Multichannel:** S/PDIF carries 2 channels of PCM, or compressed Dolby Digital / DTS 5.1 (IEC 61937)
  as data. The ADAU1466 can't decode Dolby/DTS, so it could only pass such a stream through (S/PDIF Rx → Tx
  with SPDIFTX_INPUT, no processing). For multichannel PCM between two ADAU1466 boards use TDM, not S/PDIF.

## Power

All rails are made on this board from **+VIN, 5–13.2 V** (CN1; [D2](../../hw_review_DSP_board.md#d2), [power architecture](../../hw_review_DSP_board.md#power-architecture)).

| Rail | Regulator | Loads | Load (typ / max) |
|---|---|---|---|
| 3.3 V | U1 AP63203 (fixed, 1.1 MHz) | ADAU1466 IOVDD/AVDD/PVDD, XU316 VDDIOL/R/T + USB_VDD33, flash, optical receiver | ~0.3 / 0.35 A |
| 1.2 V | U2 AP63201 (adj., 500 kHz, PWM only) | ADAU1466 DVDD (VDRIVE → GND, no PNP) | 0.22–0.33 / 0.49 A (0.92 A hot worst case) |
| 0.9 V | U3 AP63201 (adj.) | XU316 VDD; PLL_AVDD via ferrite + 1 µF | 0.3 / 1.0 A |
| 1.8 V | U8 TLV75518 LDO from 3.3 V | XU316 VDDIOB18, USB_VDD18, JTAG VREF (net `+1V8`) | ~50 mA |

- **Sequencing:** 3.3 V first, then both AP63201s through EN from 3.3 V. That gives IOVDD before
  DVDD (ADAU1466) and VDD within 50 ms of VDDIO (XU316). The 1.8 V LDO follows 3.3 V.
- **XU316 rule (datasheet §14):** with 3.3 V on VDDIOL/R/T, either hold RST_N low until those
  rails are valid, or make sure they're valid by the time VDDIOB18 and VDD are. Don't turn on
  VDDIOB18 last.
- **0.9 V accuracy:** XU316 VDD must stay within 0.855–0.945 V (abs. max 1.05 V). Check the
  load-step dip on the first board.
- **Input:** C58 47 µF bulk at CN1, plus 10 µF + 100 nF at each buck's VIN. The bucks' 4 ms soft-start limits inrush.

### Input voltage 5–13.2 V

Changed 2026-12-05: on NeatAmp the board is fed from the main board's **+13.2V** (U1 LMQ66430 output,
tapped before the L3 ferrite that feeds the GVDD LDO). Before, it was fed from 5V_PVDD (U3). Standalone it runs from
USB 5 V ([standalone](#standalone-operation-powered-from-usb-c)). No DSP-board part had to change:

| Check | 5 V in | 13.2 V in |
|---|---|---|
| AP63203 / AP63201 input range 3.8–32 V | ✓ | ✓ |
| Input caps C30/C31, C38/C39, C47/C48, C58: 50 V | ✓ | ✓ |
| U1 EN tied to VIN (abs. max VIN + 0.3 V) | ✓ | ✓ |
| 0.9 V buck on-time at 500 kHz: 0.9/VIN × 2 µs | 360 ns | 136 ns, **t_ON(min) = 80 ns** (AP63201 datasheet): ✓ 1.7× margin |
| Inductor ripple, 6.8 µH: 3.3 V (1.1 MHz) / 1.2 V / 0.9 V (500 kHz) | 0.15 / 0.27 / 0.22 A | 0.33 / 0.32 / 0.25 A, all far below the 4.5 A Isat |
| CN1 current (≈ 2.0 W typ / 3.3 W max in) | 0.4 / 0.65 A | **0.15 / 0.25 A** |

Effect on the main board (both bucks are 3 A LMQ66430s from 35 V):

| Main rail | DSP on 5V_PVDD (before) | DSP on +13.2V (now) |
|---|---|---|
| U3 5 V (ESP32 via U4, DAC_DVDD, +3.3VA DAC analog LDO, LEDs) | ≈ 0.9–1.2 A | ≈ 0.5 A |
| U1 13.2 V (TAS3251 GVDD + VDD ≈ 90 mA via the TPS7A4701 LDO) | ≈ 0.1 A | ≈ 0.25–0.35 A |

- **Main gain: noise, not efficiency.** The DSP's load steps (XU316 core up to 1 A at 0.9 V, ADAU1466
  program changes) no longer disturb the rail that feeds the ESP32 and the DAC's digital and analog LDO
  supplies. On 13.2 V they only reach the GVDD LDO, behind the L3 ferrite and the TPS7A4701 (a quiet,
  high-PSRR LDO). Gate drive is far less sensitive than the DAC supplies.
- **Heat stays about the same:** 35 → 13.2 V on U1 is more efficient than 35 → 5 V on U3 (which runs at its
  minimum on-time). The DSP's own bucks lose a little more from 13.2 V (≈ +0.2 W on this board). The total is
  within about ±0.1 W, but ≈ 0.3 W moves from main U3 to U1 and this board.
- U3 and U1 both get headroom. The cable carries 2.6× less current, so XH contact and cable drop no longer matter.

### Buck converters U1–U3 (2026-12-02)

All on the **Power DC** sheet (A4: U1 and U2 in the top row, U3 in the second row next to U8). Values follow the Diodes AP63203WU-EVM / AP63201WU-EVM user guides (`Datasheets/`). Changed 2026-12-05: the output caps are now **22 µF** (2 / 2 / 3 per rail instead of 4 / 4 / 6 × 10 µF) to save board space, and the VIN caps are 1210 X7R. The two 22 µF parts (C12891, C45783) are JLC basic parts and new in the project BOM; all other parts were already in it.

| Ref | Part | LCSC | Function |
|---|---|---|---|
| L6, L7, L8 | Sunltech **SLO0630H6R8MTT** 6.8 µH, magnetically shielded, 7.3 × 6.6 mm, 4.5 A Isat, 54 mΩ max | C207841 | U1 / U2 / U3 inductor (same part as amp L5) |
| C30, C38, C47 | 100 nF 50 V X7R 0402 | C307331 | VIN HF cap, right at pins 3/4 |
| C31, C39, C48 | 10 µF 50 V X7R 1210 | C138687 | VIN cap (EVM: 10 µF). 1210 X7R instead of the 1206 X5R basic part (C13585) because it keeps more of its capacitance at 13.2 V DC bias. Extended part, as amp C79 |
| C32, C40, C49 | 100 nF 0402 | C307331 | BST–SW bootstrap (EVM: 0.1 µF) |
| C33, C34 | 2 × 22 µF 25 V X5R 1206 (CL31A226KAHNNNE) | C12891 | 3.3V output, ≈ 26–28 µF effective at 3.3 V (datasheet: 22–68 µF) |
| C41, C42 | 2 × 22 µF 25 V X5R 0805 (CL21A226MAQNNNE) | C45783 | +1V2 output (EVM: 2 × 22 µF). Datasheet Eq. 10 needs ≈ 18 µF for a 0.5 A step with 60 mV allowed |
| C50–C52 | 3 × 22 µF 25 V X5R 0805 (CL21A226MAQNNNE) | C45783 | +0V9 output. **Keep 3, not the EVM's 2:** XU316 VDD allows only ±5 %, and Eq. 10 needs ≈ 46 µF for a 0.5 A core step within 31 mV |
| C37, C45, C56 | 100 nF 0402 | C307331 | Output HF cap |
| R9 / R10 | 49.9 kΩ / 100 kΩ 1 % 0603 | C23184 / C25803 | U2 FB: 0.8 × (1 + 49.9/100) = **1.199 V** |
| R13 / R14 | 12.4 kΩ / 100 kΩ 1 % 0603 | C22865 / C25803 | U3 FB: 0.8 × (1 + 12.4/100) = **0.899 V** |
| C46, C57 | 100 pF C0G 0402 | C1546 | Feed-forward across R9 / R13 (EVM table: 100 pF) |
| R7/R8 | 10 kΩ / 10 kΩ 1 % 0603 | C25804 | One divider (net `BUCK_EN`) drives both U2 and U3 EN from 3.3V: on at 3.3V ≈ 2.36 V (EN 1.18 V rising), off at ≈ 2.2 V. The two EN inputs draw only µA, so sharing it doesn't move the thresholds. R11/R12 removed 2026-12-08 |
| C58 | 47 µF 50 V Lelon VZH, 6.3 mm | C2902971 | `+VIN_SYS` bulk after D3 (same part as amp C5/C24/C40) |

- **U1** (AP63203, fixed 3.3 V): FB pin to 3.3V, EN tied to VIN, so it starts as soon as +VIN passes UVLO.
- **Why 6.8 µH on all three:** it's the AP63203 EVM's own value and the amp's L5, so no new part. On the 500 kHz AP63201 at 5 V in it gives ΔI_L ≈ 0.27 A on 1.2 V (≈ 30 % of the 0.92 A worst case) and ≈ 0.22 A on 0.9 V (≈ 22 % of 1 A). That's at or slightly below the usual 30–50 % but fine for peak-current mode; it means lower output ripple (≈ 1–2 mV with these caps) and still more than 0.6 A/µs of slew. If the 0.9 V load-step test (D7) is poor, **SLO0630H4R7MTT 4.7 µH** (same series and footprint) is the drop-in.
- **Shielded inductors:** SLO0630H is a molded, magnetically shielded iron-powder inductor, so little stray field reaches the XU316 crystal, the USB pair or the optical receiver. Still keep it away from Y1 and keep the SW copper small.
- **Cff:** with R13/R14 the divider ratio is only 1.125, so C57 adds just a few degrees of phase. It's fitted for consistency with the EVM table and can be DNP.
- **Layout:** the 100 nF input cap goes right at VIN/GND, the SW node and BST loop stay short, and FB is sensed at the output caps through the divider placed next to the pin, away from SW/L (same rules as the amp's U4, main review A28). U1 and U2 follow AP6320x Figure 25, with GND vias between the input and output cap GNDs and F.Cu/B.Cu GND pours, see [GND pours](#gnd-pours).

### XU316 1.8 V rail and reset

U8 LDO with C6–C8 is on the **Power DC** sheet; the U9 supervisor and the C9–C11 decoupling are on the **USB Audio XU316** sheet.

| Ref | Part | LCSC | Function |
|---|---|---|---|
| U8 | TI **TLV75518PDBVR**, 1.8 V 500 mA LDO, SOT-23-5 | C2877863 | 3.3 V → `+1V8`. EN tied to IN |
| C6, C7 | 1 µF 0603 | C5199872 | U8 input and output caps (datasheet: ≥ 1 µF each) |
| C8 | 10 µF 1210 | C138687 | `+1V8` bulk (XU316: ≥ 10 µF per supply) |
| C9, C10 | 100 nF 0402 | C307331 | At XU316 VDDIOB18 pins 17 and 26 |
| C11 | 1 µF 0603 | C5199872 | At XU316 USB_VDD18 pin 31 (datasheet: 1–10 µF) |
| U9 | TI **TPS3808G01QDBVRQ1**, adjustable supervisor, SOT-23-6 | C130062 | Drives XU_RST_N (XU316 RST_N pin 21) |
| R5, R6 | 10 kΩ / 10 kΩ 0603 | C25804 | `+0V9` → SENSE divider. Trip 0.405 V × 2 = **0.81 V** |
| R4 | 10 kΩ 0603 | C25804 | XU_RST_N pull-up to `+1V8` (RST_N is in the 1.8 V domain) |
| C12 | 100 nF 0402 | C307331 | U9 VDD decoupling |

Datasheets: [`tlv755p.pdf`](../../Datasheets/tlv755p.pdf), [`tps3808.pdf`](../../Datasheets/tps3808.pdf).

How the reset works:

- U9 runs from 3.3 V and watches **`+0V9`** (XU316 VDD). It releases XU_RST_N **20 ms** after
  `+0V9` rises above 0.81 V (CT left open = fixed 20 ms).
- `+0V9` is the last rail up (U3's EN comes from 3.3 V, and the 1.8 V LDO follows 3.3 V at once).
  So 3.3 V I/O and `+1V8` are valid before reset is released, as datasheet H.3 requires. The
  XU316's own power-on reset still watches VDD and VDDIOB18 as well.
- **~MR = DSP_RESET** (CN2 pin 3, from the ESP32): the ESP32 resets the XU316 together with the
  ADAU1466. MR has an internal 90 kΩ pull-up to 3.3 V, so it stays inactive if the ESP32 isn't driving it.
- U9's output is open-drain, so the XTAG4 can also pull XU_RST_N low through CN5 pin 10.
- **Package:** the SOT-23-6 version is used because TI's own TPS3808G01DBVR (C19653) is out of stock
  at LCSC. The WSON version (TPS3808G01DRVR, C477447) has a **different pinout**, so don't swap it in
  without changing the symbol.

---

## ADAU1466 boot, control and reset

(2026-12-04) Two ways to load the DSP program, chosen by DSP_SELFBOOT (CN2 pin 6, U4 pin 34):

| Mode | DSP_SELFBOOT | Who loads the program |
|---|---|---|
| NeatAmp (first application) | ESP32 drives it **low** | ESP32 over I²C (DSP_SDA/SCL → U4 pins 30/31, address 0x38: ADDR0/1 pins 33/32 to GND) |
| Standalone | R17 10 k pull-up → **high** | U4 itself, from U11 at every rising edge of RESET |

- **U11 M95M01-R** (ST, 1 Mbit SPI EEPROM, LCSC C111166) on the ADAU1466 SPI master port
  (pins 26–29). Same type and size as the 25AA1024 on EVAL-ADAU1466Z. R16 pulls SS_M/MP0
  high, which selects SPI (not I²C) self-boot and keeps U11 deselected.
- **No programming connector.** SigmaStudio writes U11 *through the DSP*: "Self-boot Memory →
  Write Latest Compilation through DSP" loads a small program into U4, which copies the image
  out of its master port (UG-1135 p. 22). SigmaStudio only needs a link to the I²C slave port;
  on NeatAmp that can be the ESP32 as a SigmaStudio TCP/IP server (community firmware exists
  for ADAU1401/1701; ADAU1466 needs checking).
- The XU316 does **not** touch the ADAU control port: XMOS lib_i2c (v6.4.1) still does not
  support multi-master arbitration, so it cannot share the bus with the ESP32.
- **U12 TPS3808G01** holds U4 RESET (pin 24, R18 pull-up) low until +1V2 > 1.12 V
  (0.405 V × (1 + R19 12 k / R20 6.8 k); DVDD min 1.14 V) and 20 ms after (CT open).
  DSP_RESET from the ESP32 goes to its MR, like U9 for the XU316. +1V2 starts after 3.3 V,
  so IOVDD/AVDD/PVDD are already up when RESET is released.
- With DSP_SELFBOOT now pulled up, the ESP32 must drive it low *before* releasing DSP_RESET
  when it wants to boot the DSP itself.

## DSP split: ADAU1466 presets, XU316 room correction

(2026-12-04) Goal: a configurable DSP even without NeatAmp, without SigmaStudio for everyday changes.

| Layer | Runs on | Changed how often | Changed with | Stored in |
|---|---|---|---|---|
| Speaker: crossover, driver EQ, delays, limiters | ADAU1466 | rarely (per speaker build) | SigmaStudio (through the DSP to U11) | U11 EEPROM |
| 4 presets (e.g. flat / night / loudness / bypass) | ADAU1466, selected by XU_PRESET1:0 | anytime | PC app → XU316 → MP12/MP13 | preset index in XU316 flash |
| Room correction (PEQ list or FIR from REW) | XU316, before I²S | per room / per move | PC app over USB (vendor or HID requests) | XU316 QSPI flash (W25Q64, 8 MB) |
| Volume | XU316 (USB host volume) | anytime | PC / phone volume | – |
| NeatAmp only: live ADAU parameters | ADAU1466 | anytime | ESP32 over I²C (SigmaStudio-exported addresses, safeload) | ESP32 |

- **ADAU1466 budget:** 294.912 MHz / 48 kHz = 6144 instructions per sample. A stereo 2–3-way
  crossover with driver EQ uses a small part of it; 10–20 PEQ biquads of IIR room correction per
  channel would also fit. Long FIR room correction (thousands of taps per channel) would not fit
  next to the crossover - that is what the XU316 is for.
- **XU316 budget:** the vector unit does 8 × 32-bit MACs per instruction; one hardware thread
  (≥ 120 MHz with 5+ threads busy) gives roughly 1 GMAC/s, ≈ 20 k taps per sample at 48 kHz.
  XMOS USB audio (lib_xua) leaves free threads on both tiles.
- **Heat is not a limit:** XU316-C24 VDD worst case 750 mW (datasheet, budgetary), U5 sits on 9
  thermal vias into the 4-layer GND planes → a few tens of °C rise at most. U3 is rated 2 A.
- **SigmaStudio preset project:** configure MP12/MP13 (LRCLK_IN2/3 pins) as GPIO inputs with their pull-downs left on, read them with GPIO input
  cells, and use the 2-bit index to switch the preset paths or parameter sets. Programmed once
  into U11.
- **Not possible standalone:** live edits of ADAU parameters (no I²C master on the DSP board,
  see [ADAU1466 boot, control and reset](#adau1466-boot-control-and-reset)). Anything that has to
  change often goes on the XU316 side, or becomes a preset.

## XU316 overview

The XU316-1024-QF60B-C24 (LCSC C6617472) is an XMOS **xcore.ai** chip. It has no fixed
peripherals. Instead it runs many hardware threads with exact timing, and interfaces like
I²S, TDM, S/PDIF, I²C and SPI are written in software on its ports.

| | |
|---|---|
| Cores | 2 tiles × 8 hardware threads (16 in total), 600 MHz (C24 grade) |
| RAM | **512 KB SRAM per tile** (1 MB in total). Code and data both run from SRAM |
| Flash | **None on chip.** Boots from an external QSPI flash (U7) |
| External RAM | Not needed (and the QF60 package has no LPDDR interface) |
| OTP | Small one-time-programmable memory for secure boot and keys. Not for firmware |
| USB | USB 2.0 High-Speed PHY on chip (USB_DP/DM pins 29/28) |
| PLLs | Core PLL plus an **application PLL** (fractional-N) that can make the audio MCLK |
| I/O voltages (QF60B) | Left, right and top I/O domains: **3.3 V only**. Bottom domain (XIN/XOUT, JTAG, RST_N): **1.8 V only** |
| Supplies | VDD 0.9 V, VDDIOL/R/T 3.3 V, VDDIOB18 + OTP + USB_VDD18 1.8 V, USB_VDD33 3.3 V |
| Current | VDD 300 mA typ, 1 A max |

Datasheet: [`Datasheets/XU316-1024-xcore_ai-Datasheet_2_0_0.pdf`](../../Datasheets/XU316-1024-xcore_ai-Datasheet_2_0_0.pdf)
(XMOS, v2.0.0, 2025-01-13). The older QF60B-only sheet is `Datasheets/C7397517.pdf`.

**I/O planning for the ADAU1466:** the ADAU1466 runs its I/O at 3.3 V, so put the XU316's
I²S/TDM and I²C on **left, right or top** pins (X0D…/X1D… on 3.3 V). Don't use bottom-domain
pins (1.8 V) for anything that talks to the ADAU1466.

## XU316 boot flash, crystal and JTAG

On the **USB Audio XU316** sheet, connected to U5 by net labels.

| Ref | Part | LCSC | Function |
|---|---|---|---|
| U7 | Winbond **W25Q64JVSSIQ**, 64 Mbit QSPI, SOIC-8 208 mil | C83140 | Boot flash. Symbol `Memory_Flash:W25Q32JVSS` (same pinout), footprint `Package_SO:SOIC-8_5.3x5.3mm_P1.27mm` |
| R1 | 10 kΩ 0603 | C25804 | QSPI CS_N pull-up to 3.3 V (datasheet Fig. 15) |
| C2 | 100 nF 0402 | C307331 | U7 VCC decoupling, at pin 8 |
| Y1 | YXC **X322524MOB4SI**, 24 MHz, 12 pF, ESR 50 Ω, 3225 | C70590 | XU316 system clock. Footprint `Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm` |
| R3 | 680 Ω 0402 | C25130 | Crystal drive resistor Rd (XOUT → crystal) |
| R2 | 1 MΩ 0603 | C22935 | Crystal feedback resistor Rf (XIN ↔ XOUT) |
| C3, C4 | 22 pF C0G 0402 | C1555 | Crystal load caps |
| CN5 | HX PZ1.27-2x10P TP, 2×10 1.27 mm SMD vertical header | C41376042 | Full xSYS2 header for the XTAG4 (JTAG + xSCOPE) |
| C5 | 100 nF 0402 | C307331 | CN5 VREF_JTAG (pin 1, +1V8) decoupling |
| C101 | 100 nF 0402 | C307331 | CN5 VREF_LINK (pin 11, 3.3 V) decoupling |
| R28, R29 | 43 Ω 1 % 0402, UNI-ROYAL 0402WGF430JTCE | C270600 | xSCOPE link outputs X1D18/X1D19 series resistors, close to U5 |

The crystal network follows datasheet §7.3 (Rd 680 Ω, Rf 1 MΩ, 22 pF for 12 pF crystals). USB
requires a **12 or 24 MHz** reference. Instead of Y1, a 1.8 V oscillator can drive XIN
(XOUT left open).

### QSPI boot (datasheet §9.1)

| XU316 pin | Net | U7 pin |
|---|---|---|
| X0D01 (pin 3) | QSPI_CS | 1 /CS |
| X0D10 (pin 5) | QSPI_CLK | 6 CLK |
| X0D04 (pin 59) | QSPI_D0 | 5 DI/IO0 |
| X0D05 (pin 1) | QSPI_D1 | 2 DO/IO1 |
| X0D06 (pin 60) | QSPI_D2 | 3 /WP/IO2 |
| X0D07 (pin 2) | QSPI_D3 | 7 /HOLD/IO3 |

- These pins are **fixed in the boot ROM**. They sit in the 3.3 V domains, so U7 runs from 3.3 V.
- **X0D04–X0D06 are also the boot-mode straps.** They are sampled at reset with internal
  pull-downs, and 000 = boot from QSPI flash. **Never add pull-ups on QSPI_D0–D2**
  (or "WP/HOLD" pull-ups out of habit): that changes the boot mode.
- The flash must be ready within 300 µs of power-up, or RST_N must be held low longer.
- The flash must be in normal SPI mode at reset (not QPI). xflash sets the QE bit when it
  programs the flash.

### Debug header CN5 (full xSYS2, datasheet appendix G.4)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | VREF_JTAG = +1V8 (VDDIOB18), C5 | 2 | TMS |
| 3 | GND | 4 | TCK |
| 5 | GND | 6 | TDO |
| 7 | GND | 8 | TDI |
| 9 | GND | 10 | RST_N |
| 11 | VREF_LINK = 3.3 V (VDDIOR), C101 | 12 | XL_DN1 → X1D16 (XL0 in 1) |
| 13 | GND | 14 | XL_DN0 → X1D17 (XL0 in 0) |
| 15 | GND | 16 | XL_UP0 ← R28 43 Ω ← X1D18 (XL0 out 0) |
| 17 | GND | 18 | XL_UP1 ← R29 43 Ω ← X1D19 (XL0 out 1) |
| 19 | GND | 20 | DEBUG_N / GPO, not connected |

- Pins 1–10 are the JTAG-only xSYS2 header (G.3), same pinout as the ARM Cortex 10-pin debug header.
  Pins 11–20 add the xSCOPE link on XL0 (fast printf and live data over the debug cable).
- The 2×10 header matches the XTAG4's own 20-way connector, so its cable plugs straight in.
- The header isn't keyed. Pin 1 has a filled dot on the silkscreen, next to the pin-1 tick of the
  footprint outline. Re-add it if the footprint is ever updated from the library.
- JTAG runs at **1.8 V**. XMOS says to use only 1.8 V adapters: **XTAG4 or newer**.

### Debug cable

The XTAG4 (XMOS **XA-XTAG4**) doesn't come with a target cable. You need a
**1.27 mm (0.05") IDC ribbon cable, 2×10 = 20 positions, female–female, about 150 mm**
(DigiKey description: *CBL ASSY 1.27MM 20POS F-F 150MM*).

| Cable | Where |
|---|---|
| Harwin **M50-9101042** (recommended in the XTAG4 datasheet) | [DigiKey](https://www.digikey.com/en/products/detail/harwin-inc/M50-9101042/3922577), [Harwin](https://www.harwin.com/products/M50-9101042) |
| Molex **92315-2015**, same type and length | [Mouser 1.27 mm IDC cables](https://www.mouser.com/c/wire-cable/cable-assemblies/ribbon-cables-idc-cables/?pitch=1.27+mm) |
| Generic 2×10 1.27 mm F-F, 15 cm, 2-pack (Connectors Pro 20P-FF-15CM-2PK) | [Amazon](https://www.amazon.com/Connectors-Pro-1-27mm-Ribbon-Cable/dp/B092VLS3WJ) |

LCSC / JLCPCB have no ready-made 1.27 mm 20-pin F-F cable (December 2026), only headers and a
custom cable assembly service. Order the cable together with the XTAG4. Line up the red wire
(pin 1) with the silkscreen dot.

## XU316: what the schematic still needs

All items in this section are done (schematic and PCB, 2026-12-21). The tables now describe the design as built.

Checked on 2026-12-01 against the XMOS **USB Audio reference schematic for the XU316** (XMS0021, rev 1V1).
That PDF is kept in `Datasheets/` locally but is **not in git** (licence), see `.gitignore`.
The reference is a USB DAC (PWM DAC + headphone amp); here the XU316 is only a **USB-C → I²S bridge**,
so its DAC, headphone amp, MCLK oscillator and jack parts are not needed.

Already on the **USB Audio XU316** sheet and matching the reference: QSPI flash on the boot pins with
the CS_N pull-up, 24 MHz crystal with Rd 680 Ω / Rf 1 MΩ, JTAG (TCK/TMS/TDI/TDO), `+1V8` on
VDDIOB18 (17, 26) and USB_VDD18 (31). Differences that are kept on purpose:

| Here | Reference | Why it stays |
|---|---|---|
| U9 supervisor drives RST_N | RST_N left open (internal power-on reset) | Our `+0V9` comes up last and DSP_RESET must reset the XU316 with the ADAU1466 |
| CN5 full xSYS2 2×10 1.27 mm header, with RST_N and xSCOPE | 6-pin Tag-Connect, no RST_N | Plugs straight into an XTAG4; RST_N lets xflash reset the chip |
| 64 Mbit W25Q64JV | 16 Mbit W25Q16JV | Room for a factory image plus a DFU upgrade image |
| C3/C4 22 pF | 12 pF | Load caps belong to the crystal: ours is a 12 pF-load part (C70590), theirs a low-CL Murata |

### 1. Supply pins of U5 (wired)

| U5 pins | Net | Decoupling (reference count in brackets) |
|---|---|---|
| VDD 4, 12, 19, 27, 34, 42, 49, 57, 61, 62, 63, 64 | `+0V9` | C79–C85 7 × 100 nF around the chip + C86 10 µF 0805 at U5; 6 × 10 µF at U3's output |
| PLL_AVDD 22 | `+0V9` via **L3** BLM18KG601SN1D (600 Ω, as main-board L15) + **C29** 1 µF → `XU_PLL_AVDD` | The reference ties it straight to 0V9; L3 can be swapped for 0 Ω if not needed |
| VDDIOL 8, VDDIOR 38, VDDIOT 52 | 3.3V | C87–C90 4 × 100 nF (one per pin, with USB_VDD33) + C91 10 µF 0805 |
| USB_VDD33 30 | 3.3V | (see above) |
| VDDIOB18 17, 26 / USB_VDD18 31 | `+1V8` | C9, C10 100 nF, C11 1 µF |
| GND 65 (exposed pad) | GND | 9 × 0.3 mm thermal vias (3 × 3, 1.1 mm pitch) in `NeatAmp_custom:QFN-60_..._XU316-1024_ThermalVias` |
| NC 25 | – | Open (no-connect flag) |

### 2. USB-C CN4 → XU316 USB

| CN4 pins | Connect to |
|---|---|
| DP1 A6 + DP2 B6 | joined at the connector → `USB_C_D+` → U10 UD+ (pin 8) ‖ U10 DD+ (pin 21) → `USB_D+` → U5 **pin 29** |
| DN1 A7 + DN2 B7 | joined at the connector → `USB_C_D-` → U10 UD− (pin 7) ‖ U10 DD− (pin 22) → `USB_D-` → U5 **pin 28** |
| CC1 A5, CC2 B5 | **R44 / R45, one 5.1 kΩ to `GND_USB` each** (two resistors, never one shared): marks the board as a USB device (sink), so C-to-C hosts switch VBUS on |
| SBU1 A8, SBU2 B8 | not connected |
| VBUS A4/B9, B4/A9 | `USB_VBUS` → input protection below |
| GND A1/B12, B1/A12 | `GND_USB` (see [isolation](#ground-loop-and-galvanic-isolation)) |
| SHIELD | net `USB_SHIELD` → **R50 1 MΩ** (0603, C22935) ‖ **C113 10 nF** (0402, C5137480, same part as C97/C98) → `GND_USB` (added 2026-12-12). DC bleed plus an RF path, so the shell doesn't float. Both parts sit right of shell pad 1. On B.Cu, shell pads 1–4 are tied together under the connector. If the first board needs a hard shield ground, fit a 0 Ω part in place of R50 |

- **No series resistors** on D+/D−: the XU316 PHY and the ISOUSB211 connect directly, as in the
  references. Route both segments (CN4 → U10, U10 → U5) as 90 Ω pairs, short, no stubs; the A/B join
  must be under the connector.
- **ESD:** **U18 USBLC6-2P6** (SOT-666, C2827693, < 1 pF) on `USB_C_D+`/`USB_C_D-`, its VBUS pin on
  `USB_5V`, GND on `GND_USB`. On the PCB it sits at CN4, directly on the D± lines without vias
  (ISOUSB211 datasheet 11.1). Pins 1–6 and 3–4 are flow-through pairs.
- **VBUS input:** `USB_VBUS` → **F1 PTC 1206L050YR** (C163512, 6 V, 0.5 A hold / 1 A trip) →
  **D1 TVS SMF5.0A** (C151296, 5 V standoff) to `GND_USB` → **ferrite L2 BLM31PG121SN1L** (C85841,
  120 Ω, 20 mΩ, 3.5 A; same part as main-board L6) → `USB_5V` (C13 4.7 µF). The reference fuse is
  0.35 A because that board draws little; 0.5 A hold covers [standalone power](#standalone-operation-powered-from-usb-c).
- **VBUS sense:** a self-powered USB device must not connect while VBUS is absent. Here it comes from the
  isolator: U10 **V1OK** (pin 23, high when side 1 is powered, i.e. the PC's VBUS is present, 3.3 V
  logic on the XU316 side) → `VBUS_DET` → U5 **X0D37 (pin 44, port 1N, tile 0)**. No divider needed. (Without U10 it would
  be a 15 kΩ / 22 kΩ divider from VBUS.) The firmware reads it in `XUD_HAL_GetVBusState()` (lib_xud: xcore.ai has no VBUS pin, the application supplies this function).

<a id="xu316-i2s-pins"></a>

### 3. MCLK and I²S to the ADAU1466 (tile 1, pins facing U4)

As a USB → I²S bridge the XU316 is the I²S **master**. The ADAU1466 takes the stream on a serial
input in slave mode through its ASRC ([clocking](#clocking-between-xu316-and-adau1466)), so the ADAU1466
doesn't need the XU316's MCLK.

The audio I/O runs on **tile 1** (XUD/USB on tile 0, as in the XMOS USB Audio reference firmware). The pins
were picked for routing: pins 9–14 face U4 on the PCB, and their order (13, 10, 9) matches
BCLK_IN0, LRCLK_IN0, SDATA_IN0 (U4 pins 57–59), so the three traces don't cross.

| Signal | U5 pin | Port | Net |
|---|---|---|---|
| MCLK (application PLL) | **14** X1D11 / APLLOUT | 1D, tile 1 | Read inside tile 1 on port 1D (datasheet §7.2), no loop-back wire. The pin also drives `XU_MCLK` → U20 → CN9 |
| BCLK out | **13** X1D10 | 1C, tile 1 | `XU_BCLK_U5` → R30 22 Ω → `XU_BCLK` → ADAU1466 BCLK_IN0 (57) |
| LRCLK out | **10** X1D01 | 1B, tile 1 | `XU_LRCLK_U5` → R31 22 Ω → `XU_LRCLK` → ADAU1466 LRCLK_IN0 (58) |
| SDATA out | **9** X1D00 | 1A, tile 1 | `XU_SDATA_U5` → R32 22 Ω → `XU_SDATA` → ADAU1466 SDATA_IN0 (59) |
| SDATA2 out (CN9) | **32** X1D13 | 1F, tile 1 | `XU_SDATA2` → U23 → R49 → CN9 pin 6. Second data line on the same BCLK/LRCLK (lib_xua: 4 DAC channels). Moved from pin 53 (X1D34, 1K) on 2026-12-14: pin 32 is the leftmost free pin on the bottom edge, so the line reaches the path down the left side (west of D2 and the +0V9 buck) to U23 without crossing the xSCOPE lines; pin 53 faces the C81–C85 decoupling column, U7 and the buck. C10/C90/C79 sit under pin 32: via at the pin, then B.Cu |
| SDATA in (optional, USB recording) | 39 X1D22 | 1G, tile 1 | not wired. 53 X1D34 (1K) is the last free tile-1 1-bit port |
| Preset select bit 0 | **6** X0D00 | 1A, tile 0 | `XU_PRESET0` → ADAU1466 MP12 (pin 66), internal pull-down |
| Preset select bit 1 | **7** X0D11 | 1D, tile 0 | `XU_PRESET1` → ADAU1466 MP13 (pin 69), internal pull-down |
| VBUS sense | **44** X0D37 | 1N, tile 0 | `VBUS_DET` ← U10 V1OK (pin 23) |

| Ref | Part | LCSC | Function |
|---|---|---|---|
| R30, R31, R32 | 22 Ω 0402, UNI-ROYAL 0402WGF220JTCE | C25092 | BCLK / LRCLK / SDATA series resistors, at U5 |
| R52 | 22 Ω 0402, UNI-ROYAL 0402WGF220JTCE | C25092 | MCLK series resistor at U5 pin 14 (added 2026-12-21): `XU_MCLK_U5` → R52 → `XU_MCLK` → U20/CN9. The XU316 reads MCLK inside the chip on the same pin, so R52 does not affect it |
| U20–U23 | SN74LVC1G34DBVR | C840096 | CN9 buffers (MCLK, LRCK, SCLK, SDATA2), on the DSP I2S Out sheet, placed at CN9. The XU_BCLK/XU_LRCLK taps to U22/U21 are ≈ 42/46 mm branches off the U5 → U4 lines, starting at vias next to R30/R31 pad 2 and running on B.Cu (see [CN9 input routing](#cn9-input-routing-2026-12-14)) |
| R46–R49 | 47 Ω 0402, UNI-ROYAL 0402WGF470JTCE | C25118 | Series resistors at the U20–U23 outputs (CN9 cable). 22 → 47 Ω on 2026-12-21 |
| C109–C112 | 100 nF 0402 | C307331 | U20–U23 VCC decoupling |

- **Which pins can move:** every I²S signal needs its own **1-bit port**, all on the audio tile; the presets
  are static, so any free 3.3 V GPIO works (also a bit of a wider port, like 4A3). Fixed: QSPI boot pins
  (boot ROM), JTAG, xSCOPE XL0 (X1D16–19), APLLOUT (X1D11), and the 1.8 V bottom-side pins.
- **MCLK fallback:** if jitter measurements ever ask for a crystal oscillator, feed it into a free tile-1
  1-bit port and change `PORT_MCLK_IN` in the `.xn` file.
- Unused GPIOs: leave open, as the reference does. No pull-ups on X0D04–X0D06 (boot straps).
- Pin numbers and port names must match the firmware's `.xn` file ([firmware](#usb-audio-to-i2s-firmware)).


## Programming the XU316

The flash U7 is empty on a new board, so the **first** programming needs JTAG. **CN5 is that JTAG
connector** (full xSYS2, 2×10 1.27 mm, already on the schematic). After that, updates can go over USB-C.

1. Install the free **XMOS XTC Tools**: `xcc` (compiler), `xrun` (load into RAM and run/debug),
   `xflash` (write the boot flash).
2. Connect an **XTAG4** (XMOS' USB debug adapter, 1.8 V JTAG) to CN5, pin 1 = VREF, and power the
   board: from NeatAmp (CN1), or from USB-C once [standalone power](#standalone-operation-powered-from-usb-c) is built.
3. Development: `xrun --io app.xe` loads the firmware into SRAM without touching the flash.
4. Write the flash: `xflash app.xe`. The board then boots from U7 on every power-up.
5. **Field updates over USB-C (DFU):** the XMOS USB Audio firmware supports USB DFU. After the
   first JTAG flash, new firmware can be loaded over USB-C without the XTAG.
   `xflash --factory app.xe` writes a factory image that DFU upgrades can't overwrite, so a bad
   upgrade can always fall back to it.

## USB audio to I2S firmware

XMOS provides the reference application **`sw_usb_audio`** built on **`lib_xua`**. It already does
what this board needs: a USB Audio Class 2.0 device that sends I²S/TDM to a codec or DSP. Here it
runs as a pure **USB → I²S bridge**: no DAC, no codec setup over I²C, no mixer. The PWM DAC,
headphone and jack code of the XMOS DAC reference is left out.

- **UAC2** works without drivers on macOS, Linux, Android and Windows 10 (1703) or later.
  UAC1 is optional.
- Up to 192 kHz, 24/32-bit, asynchronous mode: the host follows the board's audio clock.
- I²S or TDM, XU316 as clock master or slave.

How it's defined (names as in `lib_xua`; check them against the current XMOS docs):

1. **Board file (`.xn`):** chip type, crystal (24 MHz), flash, and the port names used, e.g.
   `PORT_I2S_DAC0`, `PORT_I2S_BCLK`, `PORT_I2S_LRCLK`, `PORT_MCLK_IN` mapped to the pins chosen
   for the ADAU1466 link, all on tile 1: `PORT_MCLK_IN` XS1_PORT_1D (APLLOUT, internal),
   `PORT_I2S_BCLK` 1C (X1D10), `PORT_I2S_LRCLK` 1B (X1D01), `PORT_I2S_DAC0` 1A (X1D00),
   `PORT_I2S_DAC1` 1F (X1D13, CN9); optional `PORT_I2S_ADC0` 1G (X1D22). Presets: tile 0 1A (X0D00) and 1D (X0D11); VBUS sense: tile 0 1N (X0D37).
   `AUDIO_IO_TILE` = 1, `XUD_TILE` = 0.
2. **Build defines (`xua_conf.h` / CMake):**

   ```c
   #define NUM_USB_CHAN_OUT   2                    // host → board
   #define NUM_USB_CHAN_IN    0                    // 2 if a capture path is wanted
   #define I2S_CHANS_DAC      2                    // I²S data lines out × 2 channels
   #define XUA_PCM_FORMAT     XUA_PCM_FORMAT_I2S   // or XUA_PCM_FORMAT_TDM
   #define CODEC_MASTER       0                    // 0 = XU316 drives BCLK/LRCLK
   #define MIN_FREQ           44100
   #define MAX_FREQ           192000
   #define MCLK_441           (512 * 44100)        // 22.5792 MHz
   #define MCLK_48            (512 * 48000)        // 24.576 MHz
   #define XUA_DFU_EN         1
   #define SELF_POWERED       1                    // 0 when powered from USB VBUS only (bMaxPower 500 mA)
   ```

3. **Board hooks:** `AudioHwInit()` and `AudioHwConfig()` run at start-up and on every
   sample-rate change. They can set up clocks or tell the ADAU1466 about the new rate.
4. **USB identity:** the vendor/product strings and the USB VID/PID. Test IDs are fine for
   prototypes. A product needs its own VID/PID (XMOS can provide PIDs under its VID).

## Clocking between XU316 and ADAU1466

**Recommended: XU316 is I²S master, the ADAU1466 takes it through its ASRC.**

- The XU316 makes the audio MCLK itself (application PLL, or an external audio oscillator if
  jitter measurements ask for one) and drives BCLK/LRCLK into an ADAU1466 serial input set as
  slave.
- That input is routed through an **ADAU1466 ASRC**, so the DSP core runs on its own clock.
  That clock is **Y2, a 12.288 MHz crystal** on XTALIN/XTALOUT (pins 21/22), as on EVAL-ADAU1466Z
  (datasheet Fig. 14): C104/C105 27 pF C0G load caps (20 pF crystal, ≈ 7 pF stray), R41 100 Ω
  damping resistor on XTALOUT. Keep all four next to U4 pins 21/22 on the top layer, short traces,
  solid GND underneath; XTALOUT must not drive anything else (use CLKOUT, pin 23).
  USB audio, the optical S/PDIF input and the DSP's I²S output to the TAS3251 then never need
  to share one clock.
- The alternative is fully synchronous: the XU316 MCLK also feeds ADAU1466 MCLKI. That avoids
  sample-rate conversion on the USB path, but the S/PDIF input still needs an ASRC, and
  switching between sources gets harder.

## Standalone operation (powered from USB-C)

Goal: the DSP board also works on its own (USB-C → I²S converter, e.g. CN3 to another DAC), powered
only from USB-C. On NeatAmp it keeps running from CN1.

```text
CN1 +VIN 13.2 V (NeatAmp) ──────────────────────────────── D3 SS34 ──┐
                                                                     ├─→ +VIN_SYS (C58 bulk) ─→ U1, U2, U3 (bucks)
CN4 VBUS ─ F1 PTC ─ D1 TVS ─ L2 ─ USB_5V ─ [JP1] ─ U19 TPS22918 ─ D2 SS34 ──┘
CN4 GND = GND_USB ─────────────────────── [JP2] ─────────────────────── GND
```

- **Diode OR instead of a power mux (2026-12-05):** with the NeatAmp input at 13.2 V, a TPS2116-type mux
  (max 5.5 V) can't be used. Two Schottky diodes are simpler here: when NeatAmp is on, 13.2 V always wins
  (D_B blocks, so **no back-feed into the PC's VBUS**); USB alone never feeds main +13.2V (D_A blocks).
  Losses: ≈ 0.1 W in D_A at 0.25 A; USB path 5 V − 0.4 V ≈ 4.6 V, still above the bucks' 3.8 V.
  SS34 (C8678) is already used on the main board (D3/D5).
- **Drawn (2026-12-10):** D3 sits between CN1 and C58 on the Power DC sheet; the bucks' input is the
  global net `+VIN_SYS`. The USB path is on the USB Isolation sheet:

  | Ref | Part | LCSC | Function |
  |---|---|---|---|
  | JP1 | solder jumper, open | – | `USB_5V` → `USB_5V_SA` (standalone only) |
  | U19 | TPS22918DBVR, SOT-23-6 | C131941 | load switch, 5.5 V 2 A; ON tied to VIN, QOD to VOUT |
  | C106 | 1 µF 0603 | C5199872 | U19 VIN |
  | C107 | 5.6 nF 0402 | C1540 | U19 CT: rise ≈ 15 ms at 5 V (SR ≈ 0.55 × CT[pF] + 30 µs/V) |
  | C108 | 100 nF 0402 | C307331 | U19 VOUT |
  | D2, D3 | SS34, SMA | C8678 | diode OR, USB side / CN1 side |
  | JP2 | solder jumper, open | – | `GND_USB` ↔ GND (standalone only) |

- **Inrush:** USB allows ≈ 10 µF directly on VBUS. C58 (47 µF) and the buck input caps (≈ 77 µF in
  all) sit behind D2, so U19 ramps them in ≈ 15 ms: ≈ 25 mA inrush. Directly on `USB_5V`: C13 4.7 µF +
  C106 1 µF (when JP1 is closed) = 5.7 µF.
- **Current budget from USB:** 3.3 V ≈ 0.3 A, 1.2 V ≈ 0.3 A, 0.9 V ≈ 0.3 A, 1.8 V ≈ 0.05 A →
  ≈ 1.7 W out, **≈ 0.4 A at 5 V** with ~85 % efficiency. That fits a USB 2.0 port (500 mA) with little
  margin; USB 3 and USB-C ports give 900 mA–1.5 A. Measure it on the first board (D7) and set
  `bMaxPower` to 500 mA.
- **JP1** and **JP2** choose the mode, so the isolation isn't bypassed by accident on NeatAmp. Both
  open on NeatAmp. Close both to run (and flash) the board from the USB-C cable alone: XTAG4 on CN5 or
  DFU over USB. JP1 without JP2 does nothing useful (U19 has no ground return).

## Ground loop and galvanic isolation

On NeatAmp, two grounds meet at this board: the PC's (through the USB cable shield/GND, PC earthed via
its PSU) and NeatAmp's (UHP-500-36, chassis earthed). That loop can bring hum and USB noise into the
amplifier. The loop has to be broken **once**, at one of two places:

| | **A. Isolate USB (recommended)** | B. Isolate the link to NeatAmp (CN1/CN2/CN3) |
|---|---|---|
| Parts | 1 × **TI ISOUSB211** (USB 2.0 isolator, Low/Full/**High Speed 480 Mbps**, reinforced isolation) between CN4 and the XU316 | Isolated DC/DC 5 V → 5 V ≥ 2 W for CN1, a 4-channel isolator for MCLK/BCLK/LRCLK/SDIN (CN3), an I²C isolator + 2 channels for DSP_RESET/SELFBOOT (CN2) |
| Power across the barrier | None: side 1 runs from the PC's VBUS, side 2 from this board's 3.3 V | The whole DSP board (≈ 2 W) through the DC/DC module |
| Audio clocks to the TAS3251 | Untouched (same ground, no isolator in the clock path) | MCLK/BCLK cross an isolator: added jitter straight into the DAC clocks |
| Noise | Low: only the USB data path crosses | The DC/DC module's switching and its barrier capacitance (tens of pF) couple noise across |
| Standalone mode | Close **JP1** (VBUS → load switch → diode OR) and **JP2** (USB GND ↔ GND); the isolator then just passes data through | Works without jumpers (DSP side is already the "USB side") |
| Cost / size | 1 SSOP-28 + a few caps | 3 isolators + DC/DC module + filtering |

**Why A:** it breaks the loop right where it enters (the USB cable), keeps NeatAmp, the ADAU1466 and the
TAS3251 on one quiet ground, and keeps the DAC's clocks off any isolator. The power question behind B
("the DSP is then powered safely") is covered too: on NeatAmp the DSP is powered from CN1 on the same
ground as the amplifier, and USB power isn't used at all while JP1/JP2 are open. The only cost of A is
the two jumpers for standalone mode, where isolation isn't needed anyway.

Implementation notes for A:

- Order: CN4 → ESD → **ISOUSB211 side 1** (D+/D−, VBUS-powered) ‖ barrier ‖ **side 2** → XU316 pins 29/28.
  CN4 GND/shield, the CC resistors, the VBUS protection and side 1 sit on a separate **`GND_USB`**
  copper area with ≥ 2 mm gap to GND (no planes crossing under the isolator). On the PCB this is the In1 `GND_USB_PLANE`, see [GND pours](#gnd-pours).
- **JP2** (solder jumper or 2-pin header) joins `GND_USB` to GND, **JP1** connects `USB_5V` to the
  diode OR (via the load switch). Both open on NeatAmp, both closed when standalone. Silkscreen the two modes.
- Optional: 1–4.7 nF Y-rated cap across the barrier (GND_USB ↔ GND) for EMC if the first board needs it.
- **On the schematic (U10 ISOUSB211DPR, LCSC C5772877)**, wired as TI datasheet SLLSFC5D Fig. 8-6
  (no external regulators):

  | U10 pins | Side | Connection |
  |---|---|---|
  | VBUS1 1, VCC1 5 | 1 (PC) | `USB_5V` (CN4 VBUS after F1/D1/L2); C13 4.7 µF |
  | V3P3V1 2 | 1 | internal 3.3 V LDO output `ISO1_3V3`; C14 100 nF |
  | V1P8V1 4, 11 | 1 | internal 1.8 V LDO output `ISO1_1V8`; 2.2 µF + 100 nF + 10 nF at each pin (C15–C20) |
  | GND1 3, 12 | 1 | `GND_USB` |
  | UD− 7, UD+ 8 | 1 | `USB_C_D-`, `USB_C_D+` to CN4 |
  | EQ10 9, EQ11 10 | 1 | `GND_USB`: no equalisation, the traces are short (datasheet 7.3.9) |
  | CDPENZ1 13 | 1 | `ISO1_3V3` (high: no charging-port advertising, this is a device) |
  | V2OK 6, NC 14 | 1 | open |
  | VBUS2 28, V3P3V2 27, VCC2 24 | 2 (XU316) | 3.3V; C21 1 µF + C22 100 nF |
  | V1P8V2 18, 25 | 2 | internal LDO output `ISO2_1V8`; 2.2 µF + 100 nF + 10 nF at each pin (C23–C28) |
  | GND2 17, 26 | 2 | GND |
  | DD+ 21, DD− 22 | 2 | `USB_D+`, `USB_D-` → U5 pins 29 / 28 |
  | V1OK 23 | 2 | `VBUS_DET` → U5 X0D37 pin 44 |
  | EQ20 20, EQ21 19 | 2 | GND |
  | CDPENZ2 16 | 2 | 3.3V |
  | NC 15 | 2 | open |

- **Heat:** with both 1.8 V rails from the internal LDOs U10 dissipates up to ≈ 0.96 W (datasheet
  8.2.3), +42 °C over ambient (fine up to 107 °C ambient). Give it copper on both sides. If it runs
  hot, feed VCC2 + V1P8V2 from `+1V8` instead (datasheet config 2 on side 2).
- **Layout:** the datasheet asks for > 8.15 mm creepage/clearance side 1 ↔ side 2 for the full rating;
  for ground-loop breaking alone the package width is enough, but keep `GND_USB` and GND copper apart
  under the chip. Smallest caps closest to the pins.
- **PCB placement (2026-12-10), after TI Fig. 8-9 and the ISOUSB211DPEVM (SBOU261):** U10 sits 3.35 mm
  further from CN4 than originally (the In1 `GND_USB`/GND split moved with it, still 2 mm wide). That leaves
  a 4.15 mm column between the CN4 pads and U10 side 1: U18 ESD inline on D± (DM top row, DP bottom row, so
  the lines run straight CN4 → U18 → U10 pins 7/8), R44/R45 at the CC1/CC2 rows, and the two 10 nF V1P8V1
  caps as vertical 0402s right at the pins: C17 at pins 3/4, C20 at pins 11/12 (GND pad facing the GND pin).
  The other side-1 caps sit above (pins 1–5) and below (pins 11–13) U10. Side 2: a 0402 column at the pins
  (C22 3.3V at pins 27/28, C25 at pin 25, C28/C27 at pin 18), C23 and C24 (vertical 0402 next to C23, GND pads together) above, C26/C21 below (no room above for C21; C6, 1 µF on 3.3V, sits 4.7 mm from pin 28); the ≈ 0.85 mm
  strip between that column and the U5 caps (C90) is kept free for the D± pair to U5 pins 28/29, which is
  what limits how far U10 can move. JP1/JP2 straddle the `GND_USB`/GND gap below U10; U19 and its caps sit
  on the GND side next to D2.
- **Side 1 parts (2026-12-10):** VBUS chain F1/D1/L2, CC resistors R44/R45, ESD U18, JP1, JP2 are on
  the schematic. Total capacitance on `USB_5V` must stay < 10 µF (C13 4.7 µF + C106 1 µF).
- **No isolator on the I²S link to the main board (2026-12-22).** The DSP and amp grounds are already one
  ground through CN1 (power) and CN2 (control), and the only loop, to the PC, is broken by U10. An isolator
  on CN3 alone would change nothing. Making it work would need option B, and that adds isolator jitter on
  the TAS3251 MCLK/BCLK and couples DC/DC noise across the barrier.
- The **optical input and output** (U6, U13) are galvanically isolated: playing from a PC over TOSLINK has no loop at all.
  The **coax input and output** (CN7, CN6) are isolated by T1, see [S/PDIF input and output](#spdif-input-and-output).

---

## Signal integrity and EMI review (2026-12-21)

Review of the fully routed board (commit e0cb17d). The numbers below were measured on the PCB with
KiCad's Python API: net length, layers and vias, and the In1/In2 copper under each track after a zone refill.

**Board state:** routing complete. DRC with zones refilled: 0 unconnected, no copper errors, 146 silk
warnings. Checked against JLC 4-layer 1.6 mm, 1 oz / 0.5 oz (JLC04161H-7628):

| Item | Smallest on the board | JLC minimum |
|---|---|---|
| Track | 0.15 mm | 0.09 mm |
| Clearance | 0.10 mm (JTAG/xLink rule only), 0.15 mm elsewhere | 0.09 mm |
| Via (diameter/drill) | 0.45/0.25 mm | 0.2 mm drill |
| Annular ring | 0.10 mm | 0.075 mm |
| Hole to hole | ≥ 0.3 mm | 0.2–0.25 mm |
| Copper to edge | 0.3 mm | 0.2 mm |

No vias sit in SMD pads. C47, U12, R17, U11, CN5 pins 4/10 and R27 had vias in their pads; those were
moved out, because the board is ordered without filled vias.

### Will it work as routed

Yes, nothing found should stop it working.

- **Short critical nets on F.Cu over the solid In1 GND plane:**

  | Net | Length |
  |---|---|
  | Y1 crystal (XU_XIN, XU_XOUT) | 8.4 / 5.6 mm |
  | Y2 crystal (ADAU_XTALIN, XTALOUT) | 6.1 / 6.7 mm |
  | USB_D± | 6.7 mm |
  | USB_C_D± (over `GND_USB`) | ≈ 8–9 mm |
  | QSPI lines | 6–21 mm |
  | U5 → R30/R31/R32 I²S | 5–6 mm |

- **The long clock lines have 22 Ω series resistors at the driver:** XU_BCLK 61 mm, XU_LRCLK 69 mm, XU_SDATA
  24 mm; the CN3/CN8/CN9 cable lines have 47 Ω (after U16/U17/U20–U23 for MCLK and CN9, RN1/RN2 for CN3/CN8). One-way delay on FR4 is
  ≈ 6–7 ps/mm, so 40–70 mm is 0.25–0.45 ns, shorter than typical CMOS edges. Expect some overshoot,
  not double clocking.
- **Two clocks had no series resistor; 22 Ω added (2026-12-21), placed 1.4 mm from each pin:**

  | Net | Frequency | Length and route | Added |
  |---|---|---|---|
  | `XU_MCLK` | 24.576 MHz | 49 mm, U5 pin 14 → U20 | **R52** at U5 pin 14 (`XU_MCLK_U5` → R52 → `XU_MCLK`) |
  | `U4_CLKOUT` | MCLK | 44 mm on F.Cu → U17, then U16 at the far end | **R51** at U4 pin 23 (`Net-(U4-CLKOUT)` → R51 → `U4_CLKOUT`) |

  Without them, both lines overshoot at the far end. That is harmless for the LVC1G34 inputs but adds
  emissions. Place each resistor within a few mm of its pin; up to ≈ 10–15 mm still works as source
  termination.
  - **R52:** there is no F.Cu room right at pin 14. It can sit on F.Cu between the pin and a new via, or
    after the first B.Cu leg with a via up and down.
  - **R51:** fits on the diagonal leaving pin 23, in the x 97–100 channel.
  - **U16 and U17 on one line:** U17 sits partway along, so it sees a short step on the edge. The
    round trip to U16 and back is ≈ 0.2 ns, much shorter than the edge, so it doesn't matter.

  Also set the **lowest drive strength and slow slew** on these pins in firmware. The XU316 sets this per
  port; the ADAU1466 sets it per pin in SigmaStudio.
- **CN9 branch on XU_BCLK:** the ≈ 42 mm branch on the ADAU1466 BCLK input stays. With 22 Ω at the source,
  ringing is unlikely; see [CN9 input routing](#cn9-input-routing-2026-12-14) for the 0 Ω/22 Ω fallback.

### Noise toward the other boards (most important first)

1. **I²S cables CN3/CN8/CN9.** These are the biggest noise source for the amps. Each 6-pin XH cable carries
   MCLK (12.288/24.576 MHz) and BCLK with **one GND wire for four signals**. Such a cable radiates
   well, and its return current runs in the amp's ground.
   - Cable-side series resistors raised from 22 Ω to **47 Ω** (done 2026-12-21, values only, no PCB change). Slower
     edges, and a better match to the cable. Timing margin at 3–25 MHz allows it. Per cable:

     | Cable | Goes to | MCLK | SCLK (BCLK) | LRCK | SDIN |
     |---|---|---|---|---|---|
     | CN3 | Main amp (TAS3251) | R39 (after U16) | RN1 B | RN1 A | RN1 C |
     | CN8 | Second amp | R40 (after U17) | RN2 A | RN1 D | RN2 B |
     | CN9 | Amp straight from the XU316 | R46 (after U20) | R48 (after U22) | R47 (after U21) | R49 (after U23) |

     - Most important: **MCLK** (12.288/24.576 MHz) and **SCLK** (up to 12.288 MHz). LRCK
       (48–192 kHz) and SDIN change far less often, but RN1/RN2 are 4-resistor arrays: one value covers
       all four lines in each.
     - CN3/CN8 SCLK, LRCK and SDIN come straight from the ADAU1466 pins through RN1/RN2, with no buffer.
     - Only the cables that are fitted matter: CN3 always, CN8 with a second amp, CN9 only in the
       minimal build.
   - Turn off the outputs you don't use in firmware (ADAU1466 OUT1 → CN8, the XU316 CN9 clocks).
   - Keep the cables short.
2. <a id="mounting-holes-to-gnd"></a>**Mounting holes on GND (changed 2026-12-22).** Without them, GND reaches the main
   board only through CN1 pins 3/4 and pin 1 of CN2/CN3/CN8/CN9. At RF those wires are inductive (≈ 100 nH
   each), so the DSP ground moves relative to the amp ground and clock noise becomes common-mode current on
   every cable. Four metal standoffs (a few nH in total) hold the two grounds together and are usually the
   biggest EMI gain for stacked boards. They add no new ground loop: the two GNDs are already joined by the
   cables.

   | DSP hole | Main hole | Position | Net |
   |---|---|---|---|
   | MH1 | MH2 | (65.75, 30.07) | **GND** |
   | MH2 | MH5 | (121.5, 30.0) | **GND** (main side sits in the U3 buck GND pour) |
   | MH3 | MH6 | (107.5, 146.0) | **GND** |
   | MH5 | MH3 | (65.70, 146.28) | **GND** (next to main CN1, the power entry) |
   | **MH4** | **MH7** | (65.6, 92.5) | **No net, on both boards.** The 7 mm pad spans y 89–96, across the USB isolation gap (`GND_USB_PLANE` ends at y 92, `GND_PLANE` starts at y 94). GND there would sit within zone clearance of `GND_USB` and bridge the isolation |
   | — | MH1, MH4 | x ≈ 220 | No net: chassis-only holes inside the speaker LC output pours (`LC_A+`, `LC_B-`) |

   - Pads use a solid zone connection (they're never soldered). DRC is unchanged on both boards (0 errors,
     0 unconnected; silk warnings only). The holes are "board only" footprints with no schematic symbol, so
     the net is set on the PCB; check after an *Update PCB from Schematic* that they're still GND.
   - All four shared holes are on the main board's digital/left side, away from the AGND island under the
     TAS3251 (x 108–146, y 62–98). The DSP's DC return (≈ 150 mA) now mostly flows through them.
   - **Standoffs:** metal between the boards (MH4 can be metal or nylon; its pads are no-net on both
     boards). The M3 thread passes through the main-board hole into the standoff underneath, so a metal
     standoff **under** a GND hole bonds circuit GND to the chassis. Bond it at **one** point only: a metal
     standoff under main MH3 (next to CN1), nylon under MH2/MH5/MH6/MH7 and MH1/MH4. Several chassis bonds
     would let the PSU's common-mode current (through its Y-caps to the earthed chassis) flow across the
     main board's GND plane. If hum or buzz shows up on the bench, try a nylon standoff under MH3 as well
     (circuit GND floating from the chassis).
3. **B.Cu clocks over In2 (corrected 2026-12-21).** In2 is a full plane: `PWR_3V3` is priority 0 and
   covers the board with the same outline as the In1 GND plane. The `PWR_0V9`, `PWR_1V2` and `PWR_USB_5V`
   islands sit inside it at priority 1. So there is nothing left for an In2 GND fill. The places with no In2
   copper under the B.Cu clocks come from two things:
   - **Via clearance holes**, ≈ 1.2 mm each, as on any plane.
   - **Power tracks routed on In2**, which cut slots into the 3.3V plane:

     | Track on In2 | Length |
     |---|---|
     | `+1V8` | 87 mm |
     | `+1V2` | 15 mm |
     | `+0V9` | 15 mm |
     | `ADAU_AVDD` | 14 mm |
     | `3.3V` | 13 mm |
     | `ADAU_PVDD` | 4 mm |

   The B.Cu clocks (XU_BCLK, XU_LRCLK, XU_MCLK, XU_SDATA2, COAX_TX_AC, xLink) cross these tracks at 25
   points, mostly under the dense area below U5. At 19 of them a 3.3V/GND decoupling cap is within
   0.2–3.3 mm (C90, C89, C21, C22, C91, C110), which gives the return current a path across the slot.
   Farthest from a cap:
   - XU_LRCLK at (94.4, 93.7): 6.7 mm to C91.
   - The XU_BCLK/XU_LRCLK crossings of `ADAU_AVDD` near U4: 3.6–4.4 mm to C59/C100.

   With 22 Ω on every clock and 3–25 MHz signals, the effect is small. **No change:** rerouting `+1V8` off
   In2 would mean redoing the area under U5 for a minor gain. If emissions testing points here, a 100 nF
   3.3V–GND cap near (94.4, 93.7) is the first thing to try.
4. **The rest looks fine:**
   - The bucks use shielded SLO0630H inductors and their own local GND pours (see
     [Buck converters](#buck-converters-u1u3-2026-12-02)).
   - The XU316 core (600 MHz) and the ADAU1466 core (294.912 MHz) are internal, decoupled at the pins
     over a solid In1.
   - USB is isolated by the ISOUSB211. The optional 1–4.7 nF Y-cap across the barrier is noted in
     [Ground loop and galvanic isolation](#ground-loop-and-galvanic-isolation).

### Actions before ordering

State on 2026-12-21. The board is routed and DRC-clean apart from silkscreen.

| # | Action | Effort | State |
|---|---|---|---|
| 1 | ~~In2 GND fill: not needed. In2 is already a full 3.3V plane; the gaps are via holes and In2 power tracks next to decoupling caps (see item 3 above)~~ | — | Dropped 2026-12-21 |
| 2 | ~~DSP MH1/MH2/MH3/MH5 and main MH2/MH3/MH5/MH6 to GND; DSP MH4/main MH7 stay no-net (USB isolation gap). Metal standoffs between the boards, one chassis bond under main MH3 ([details](#mounting-holes-to-gnd))~~ | ~~PCB pad nets, both boards~~ | Done 2026-12-22 (reverses the 2026-12-21 decision) |
| 3 | ~~Cable-side series R 22 → 47 Ω:<br>• R39, R40, R46–R49 → C25118 (0402WGF470JTCE)<br>• RN1, RN2 → C55183 (4D02WGJ0470TCE, JLC **Extended**: one setup fee)~~ | ~~Values only, schematic and PCB fields~~ | Done 2026-12-21 |
| 4 | ~~22 Ω series on U4 CLKOUT (R51) and XU316 MCLK (R52), placed 1.4 mm from the pins~~ | ~~Schematic + PCB~~ | Done 2026-12-21 |
| 5 | **Silkscreen cleanup:** 146 warnings (80 silk over copper, 62 overlaps, 4 at the board edge). Fix the edge ones and any reference on a pad; JLC clips silk on pads | PCB only | **Open** |
| 6 | ~~**ERC:** 0 errors, 180 warnings, same count in KiCad and `kicad-cli sch erc NeatAmp_DSP.kicad_sch`. All 180 are `pin_to_pin` on pins of type *Unspecified* in the imported symbols (U4, U5, U10, U13–U23, U2/U3, T1); each was checked and is the intended connection. The one error, U19 QOD tied to VOUT (TPS22918 quick discharge, intended), is excluded; its exclusion was moved to the new U19 position after the sheet rearrangement~~ | ~~Schematic~~ | Done 2026-12-21 |
| 7 | **Second DRC opinion:** `kct check NeatAmp_DSP.kicad_pcb --mfr jlcpcb --layers 4 --copper 1` (DFM: acid traps, slivers, THT-to-SMD spacing) | Read-only check | **Open** |
| 8 | **BOM fields:** every assembled part has an LCSC number; 115 parts have no `Manufacturer` field (wanted by the project rules, not needed by JLC) | Schematic fields | Optional |
| 9 | **Fab files** into `jlcpcb_export/`:<br>• Gerbers + drill, zipped<br>• BOM (Comment, Designator, Footprint, LCSC)<br>• CPL (Designator, Mid X/Y, Layer, Rotation); check the rotations in JLC's viewer | Export | **Open** |
| 10 | **Order options:** JLC04161H-7628, 1.6 mm, 1 oz / 0.5 oz, PCBA Standard (top side), ≥ 70 × 70 mm OK | Order | **Open** |
| 11 | **Mechanics:** standoff height vs the C4 can and the CN7 XH plug under the board edge ([D1](../../hw_review_DSP_board.md#d1)); check against the main board 3D. Stack preview: `tools/assembly_3d.py --height 15 --height 20` (renders in `KiCADv10/assembly/`, cable plugs not modelled) | Review | **Open** |
| 12 | Lowest drive strength and slow slew on XU_MCLK, U4_CLKOUT and the cable outputs; turn off unused outputs | Firmware / SigmaStudio | After assembly |
| 13 | Bench tests for the first board ([D7](../../hw_review_DSP_board.md#d7)): rails, clocks at U4/U20 with a short ground spring, USB enumeration, I²S to the amp | Bench | After assembly |

---

## Open items

Tracked in the **[DSP board hardware review](../../hw_review_DSP_board.md#open-items)**:

| Item | What | State |
|---|---|---|
| [D1](../../hw_review_DSP_board.md#d1) | Board skeleton, outline, standoffs, parts | ~~Done: outline 71.3 × 124.3 mm, 5 standoffs, cut-outs for C4, SW1/SW2 and the main CN1.~~ Open: standoff height vs the C4 can and the main CN7 XH plug ([action 11](#actions-before-ordering)) |
| [D2](../../hw_review_DSP_board.md#d2) | Regulators 3.3 / 1.2 / 0.9 V, EN sequencing | ~~Done: schematic, placement and routing (`BUCK_EN` and `+VIN_SYS` to U2 finished 2026-12-21); U3 output labelled `+0V9`.~~ Rails, start-up order and the 0.9 V load step are checked on the bench (D7) |
| [D3](../../hw_review_DSP_board.md#d3) | ~~XU316 flash, crystal, JTAG~~ | ~~Done: schematic and PCB (QSPI 2026-12-14, Y1 2026-12-11, JTAG and xLink to CN5 2026-12-21)~~ |
| [D4](../../hw_review_DSP_board.md#d4) | ~~XU316 1.8 V LDO and reset supervisor~~ | ~~Done: schematic and PCB (U8 and U9 routed)~~ |
| [D5](../../hw_review_DSP_board.md#d5) | ~~XU316 power pins, USB-C, I²S/I²C pins, ADAU1466 wiring, ERC~~ | ~~Done: schematic complete. ERC has 0 errors and 180 checked `pin_to_pin` warnings (2026-12-21). 22 Ω series R51/R52 on CLKOUT/MCLK added; cable resistors are 47 Ω~~ |
| [D6](../../hw_review_DSP_board.md#d6) | Layout rules | ~~Routing complete. DRC (2026-12-22, zones refilled): 0 errors, 0 unconnected, 146 silk warnings; no vias in SMD pads.~~ Open: silkscreen cleanup and the `kct` DFM check ([actions 5, 7](#actions-before-ordering)), then the fab files and the order (actions 9, 10) |
| [D7](../../hw_review_DSP_board.md#d7) | Bench tests for the first board | Open, after assembly ([action 13](#actions-before-ordering)). Firmware: drive strength, slew and unused outputs (action 12) |
| [D8](../../hw_review_DSP_board.md#d8) | Standalone power from USB-C (VBUS protection, diode OR + load switch, JP1) | ~~Done: schematic and PCB routed.~~ Open: USB current at full load and inrush on the bench (D7) |
| [D9](../../hw_review_DSP_board.md#d9) | USB ground-loop isolation (ISOUSB211, GND_USB, JP2) | ~~Done: schematic and PCB routed; `GND_USB`/GND gap ≥ 2 mm on all layers.~~ Open: U10 temperature and the hum test with a PC plugged in (D7); the Y-cap across the barrier only if EMC needs it |
| [D10](../../hw_review_DSP_board.md#d10) | S/PDIF in/out, optical + coax | ~~Done: schematic and PCB routed.~~ Open: firmware `SPDIF_TX_PIN` (0xF798) bit 4 = 1 (SPDIFOUT pull-down); bench tests of levels, lock and MP9 switching |
