# NeatAmpTAS3251 — 2 × 170 W Class-D Amplifier with I²S Input, ESP32-S3 Control and DSP-Ready Design

> ⚠️ **Hobby project.** No deadlines, no warranties, no guarantees. Use at your own risk.

<p align="center">
  <img src="Pictures/PCB_3D.png" width="900">
</p>

A stereo Class-D power amplifier built around the **Texas Instruments TAS3251**
(digital-input, 2 × 175 W into 4 Ω). It takes I²S audio directly, so there is no
analog input stage to add noise. An **ESP32-S3** configures and supervises the
amplifier over I²C (volume, EQ, faults, power sequencing), and the board is
prepared for an **ADAU1466 DSP**. A single 35 V supply feeds the power stage. Low-noise
buck + LDO rails derived from it supply everything else, and USB-C powers the digital side for
programming.

This README describes **V1.3**, the current design (KiCad 10, layout in progress).
The V1.0/V1.1 prototype boards (rework and tests) are covered in [Readme1.0.md](Readme1.0.md),
and the stacked DSP board (ADAU1466 + XU316 USB audio) in its own
[DSP board README](KiCADv10/DSP_Board/README.md).

---

## Contents

- [At a glance](#at-a-glance)
- [Project status](#project-status)
- [Documentation map](#documentation-map)
- [What's new in V1.3](#whats-new-in-v13)
- [V1.0/V1.1 boards: rework and tests](#v10v11-boards-rework-and-tests) → [Readme1.0.md](Readme1.0.md)
- [DSP board](#dsp-board) → [DSP board README](KiCADv10/DSP_Board/README.md)
- [Building a V1.3 board](#building-a-v13-board)
- [Hardware description](#hardware-description)
  - [IC overview](#ic-overview)
  - [Power supply](#power-supply)
  - [Protection](#protection)
  - [TAS3251 amplifier](#tas3251-amplifier)
  - [ESP32-S3 controller](#esp32-s3-controller)
  - [I²S audio input](#i2s-audio-input)
- [Production details (JLCPCB)](#production-details-jlcpcb)
- [Design files and tools](#design-files-and-tools)
- [Revision history](#revision-history)
- [Next versions: ideas](#next-versions-ideas)
- [Original project and license](#original-project-and-license)

---

## At a glance

| | |
|---|---|
| Amplifier | TI TAS3251, stereo BTL, **2 × 175 W into 4 Ω** at 35 V, digital (I²S) input, built-in DSP |
| PWM frequency | 600 kHz (set by R38, selectable 600 / 500 / 450 kHz) |
| Output filter | 10 µH + 1.05 µF film caps per leg (f₀ ≈ 49 kHz). Footprints for MA5172-AE (THT; 7 µH MA5173-AE is the same family) and Coilcraft XGL1712 (SMD) |
| Supply | One external **35 V** supply (Mean Well UHP-500-36, trimmed). USB-C 5 V for the digital side only |
| Controller | ESP32-S3-WROOM-1U-N8R8 (Wi-Fi, 8 MB flash, 8 MB Octal PSRAM), firmware in [`tas/`](tas/README.md) |
| DSP | Stacked DSP board (ADAU1466 + XU316 USB audio) on CN6/CN7/CN8, see the [DSP board README](KiCADv10/DSP_Board/README.md) |
| Protection | 5 A slow-blow fuse, reverse-polarity P-FET, 36 V TVS, pop-free power sequencing with PVDD monitoring |
| Cooling | ATS heatsink designed for TI's TAS3251EVM, bonded to board GND |
| PCB | 162.55 × 124.43 mm, 4 layers, 2 oz outer copper, JLCPCB assembled (top side) |
| Design tool | KiCad 10 (V1.3). EasyEDA Pro for V1.0–V1.2 |

<p align="center">
  <img src="Pictures/PCB_3D_TOP.png" width="900">
</p>
<p align="center"><em>V1.2 PCB, top view (V1.3 renders will follow when the layout is finished)</em></p>

---

## Project status

| Version | Tool | State |
|---|---|---|
| V1.0 | EasyEDA Pro | 5 boards built (JLCPCB). Needs rework before use, see [Readme1.0.md](Readme1.0.md) |
| V1.1 | EasyEDA Pro | USB-C orientation fix. Same rework as V1.0 otherwise |
| V1.2 | EasyEDA Pro | Layout done, DRC clean, **not produced**. Superseded by V1.3 |
| **V1.3** | **KiCad 10** | **Schematic done (ERC clean). PCB routed (0 unconnected); final DRC/silkscreen/DFM fixes open.** Not yet produced |
| DSP board 0.1 | KiCad 10 | Schematic done, PCB routed (DRC 0 errors); silkscreen and DFM checks open. See the [DSP board README](KiCADv10/DSP_Board/README.md) and its [review](hw_review_DSP_board.md#open-items) |

**What's left before V1.3 can be ordered** is tracked in the review's
[open items summary](hw_review_2026-11-06.md#open-items):

- [pending actions](hw_review_2026-11-06.md#pending): routing, silkscreen, BOM, firmware, docs
- [parts to buy separately](hw_review_2026-11-06.md#purchase)
- [bottom-side parts](hw_review_2026-11-06.md#bottom-parts)
- [bench tests](hw_review_2026-11-06.md#hw-tests) for the first boards; the ones that can already run on
  V1.0/V1.1 boards (and which V1.3 decision each one feeds) are in [Readme1.0.md](Readme1.0.md#2-tests-on-v10v11-before-v13-is-finalised)

⚠️ No revision has been validated in real operation yet. Treat the design as
experimental until the bench tests are done.

---

## Documentation map

| Document | What's in it |
|---|---|
| This README | Overview, V1.3 hardware description, building a V1.3 board |
| [Readme1.0.md](Readme1.0.md) | V1.0/V1.1 boards: what to rework to get close to V1.3, and the bench tests to run on them before V1.3 is ordered |
| [KiCADv10/DSP_Board/README.md](KiCADv10/DSP_Board/README.md) | DSP board (ADAU1466 + XU316): connectors, power, XU316 boot flash/crystal/JTAG, programming, USB audio → I²S |
| [hw_review_2026-11-06.md](hw_review_2026-11-06.md) | Full hardware review: every finding (P0 fixes, P1 savings, P2 improvements) with reasoning, datasheet references and status. Starts with the **open items summary** |
| [neatamp-full-review.md](neatamp-full-review.md) | Review of both boards on 2026-12-23 (ERC/DRC, netlist audit, board-to-board cables, firmware pin map, layout). Its open points are in the two review files' open-items lists |
| [u1-u3-thermal-via-and-supply-review.md](u1-u3-thermal-via-and-supply-review.md) | U1/U3 (LMQ66430) thermal vias, JLCPCB via-in-pad options and PVDDLMQ supply routing (2026-12-23), see [A33](hw_review_2026-11-06.md#pending) |
| [hw_review_DSP_board.md](hw_review_DSP_board.md) | Hardware review of the DSP board (ADAU1466 + XU316): open items D1–D7, chip data, power architecture, XU316 datasheet checklist and part decisions |
| [tas/README.md](tas/README.md) | ESP32-S3 firmware: ESP-IDF setup, build, debugging, firmware architecture, and the **step-by-step V1.0/V1.1 rework checklist** |
| [KiCADv10/README.md](KiCADv10/README.md) | How the KiCad 10 project was converted from EasyEDA, libraries and netlist checks |
| [Datasheets/](Datasheets/) | TAS3251, LMQ66430-Q1, TPS7A47, UHP-500, ADAU1462/1466, XU316-1024 (`XU316-1024-xcore_ai-Datasheet_2_0_0.pdf`, older QF60B sheet `C7397517.pdf`), heatsink datasheet and STEP |

---

## What's new in V1.3

V1.3 is the result of a full hardware review against the datasheets. The
most important changes are listed below. Each links to the detailed finding.

**Reliability and protection**

- **Reverse-polarity FET Q1 fixed.** It was mounted source-to-input on V1.0–V1.2, so it did not block a reversed supply. → [P0-6](hw_review_2026-11-06.md#p0-6)
- **F1 is now a slow-blow fuse** (0452005.MRL), sized for the 6600 µF PVDD inrush. → [P0-4](hw_review_2026-11-06.md#p0-4)
- **1 µF PVDD bypass caps right at the TAS3251 pins** (C108/C109, bottom side), as TI requires to keep output ringing below the 50 V maximum. → [V1.3-4](hw_review_2026-11-06.md#v13-4)
- **ESP32 EN pull-up** (R52 10 kΩ). EN used to float. → [P0-1](hw_review_2026-11-06.md#p0-1)
- **I²C moved off the ESP32 strapping pins** (SDA IO0 → IO47, SCL IO45 → IO21). A reset during an I²C transfer could leave the ESP32 in download mode. → [P0-2](hw_review_2026-11-06.md#p0-2)
- **C1 (feed-forward cap on the 13.2 V buck) removed.** At 10 nF it was ~50× over TI's limit. → [P0-5](hw_review_2026-11-06.md#p0-5)

**Pop-free switch-on and switch-off** → [P0-7](hw_review_2026-11-06.md#p0-7)
- RESET_AMP and ENABLE_12V are now **pulled down**: the power stage stays off until the firmware has configured it.
- **PVDD sense** divider on IO8 (R53/R54/C70): the firmware sees the supply collapse at mains-off and mutes before the power stage drops out.
- R55 10 kΩ in series with the TPS7A4701 EN pin protects it when 13.2 V is absent.

**Audio quality**

- DAC supply pins get 1 µF at the pin (C61/C67) instead of 100 nF. → [V1.3-4 #2](hw_review_2026-11-06.md#v13-4)
- DAC → SPK_IN network: 0.1 % thin-film resistors (R23–R30), C0G 1 nF, coupling caps C57–C60 moved next to the SPK_IN inputs, signal chain routed as differential pairs over a reworked AGND area. → [V1.3-4 #5](hw_review_2026-11-06.md#v13-4-f5), [P1-6](hw_review_2026-11-06.md#p1-6)
- Ferrite bead + 10 µF in front of the analog 3.3 V LDO (L15, C77). → [P2-1](hw_review_2026-11-06.md#p2-1)
- PWM frequency set by a single resistor (R38) close to the TAS3251 instead of a jumper header 35 mm away. → [V1.3-4 #6](hw_review_2026-11-06.md#v13-4-f6)

**Mechanical and PCB**

- **KiCad 10** project, 4-layer JLC041621-7628 stack-up with **2 oz outer / 1 oz inner copper** and matching design rules. → [V1.3-3](hw_review_2026-11-06.md#v13-3)
- Board **6 mm wider**: the output stage moved to the new edge.
- **Proper heatsink** (ATS-TI1OP-1099-C1-R1, made for TI's TAS3251EVM), grounded through plated mounting holes. → [V1.3-1](hw_review_2026-11-06.md#v13-1)
- 3.3 V supply connector CN5: screw terminal → JST XH 2-pin. → [V1.3-2](hw_review_2026-11-06.md#v13-2)
- Test points reduced from 30 to 15, and all useful ones are reachable with the heatsink fitted. → [V1.3-5](hw_review_2026-11-06.md#v13-5)
- H2 expansion header reduced from 2×12 to 2×7 (now CN12).
- **All connectors renamed to CN** (V1.0–V1.2 silkscreen still shows the old names):

  | V1.0–V1.2 | V1.3 | Function |
  |---|---|---|
  | U7 | CN4 | Expansion, JST XH 6-pin |
  | U10 | CN7 | DSP control (I²C, reset, selfboot), JST XH 6-pin |
  | U11 | CN8 | I²S to/from DSP board, JST XH 6-pin |
  | U14 | CN9 | ESP32 ↔ TAS3251 control jumpers, 2×4 |
  | U15 | CN10 | Power-control jumpers, 2×4 |
  | H1 | CN11 | 4-pin header |
  | H2 | CN12 | Expansion header, 2×7 |
  | H3 | CN13 | Oscillator sync (OSC_IOM/IOP) + SDOUT, 4-pin |
  | USBC1 | CN14 | USB-C |
  | — | CN6 | New: DSP board power, JST XH 4-pin |

  Text describing V1.0/V1.1 boards (rework steps in `tas/README.md`) keeps the old names on purpose.

**BOM**

- Cheaper Basic parts where the specification allows, fewer unique parts (67 → 61 LCSC part numbers). → [P1](hw_review_2026-11-06.md#p1)
- CLIP LED is now yellow (it was the same colour as FAULT).

---

## V1.0/V1.1 boards: rework and tests

The five V1.0/V1.1 prototypes are used for firmware development and first listening
tests. Moved to **[Readme1.0.md](Readme1.0.md)**:

- [what to change](Readme1.0.md#1-changes-upgrading-v10v11-towards-v13) to bring them close to V1.3
  (must-do before power-up, before full PVDD, recommended, optional, and what can't be retrofitted);
- [which tests to run on them](Readme1.0.md#2-tests-on-v10v11-before-v13-is-finalised) before V1.3 is
  ordered, and which V1.3 (or 2.0) decision each result feeds.

⚠️ Short version: on V1.0/V1.1, **check CN1 polarity before every connection** (Q1 is mounted the
wrong way round) and stay at 20–24 V PVDD until the PVDD bypass rework (A8) is done.

---

## DSP board

The ADAU1466 DSP and the XU316 USB audio interface sit on a separate 4-layer board stacked on
the main board on five M3 standoffs. It connects through **CN6** (power from +13.2V), **CN7**
(I²C, DSP_RESET, DSP_SELFBOOT) and **CN8** (I²S to the TAS3251), and makes all its own rails.
Main MH2/MH3/MH5/MH6 are GND and carry the DSP board on metal standoffs. MH7 has no net because it sits
under the DSP board's USB isolation gap; MH1/MH4 have no net too. Bond circuit GND to the chassis at one
point only: a metal standoff under MH3, next to CN1, and nylon under all the other holes
([details](KiCADv10/DSP_Board/README.md#mounting-holes-to-gnd)).
Everything about it (connectors, power, XU316 boot flash/crystal/JTAG, programming, USB audio
firmware, clocking, open items) is in the **[DSP board README](KiCADv10/DSP_Board/README.md)**.

---

## Building a V1.3 board

### 1. Order

- **PCB + top-side assembly at JLCPCB.** Settings in [Production details](#production-details-jlcpcb).
  On the BOM page, set the bottom-side parts to **Do Not Place** (list below).
- **Separate LCSC order** for the bottom-side parts: JLCPCB doesn't ship loose parts with a PCBA order.
- **Mouser** (or similar): output inductors and the heatsink.
- Hardware: 2 × metal M3 screws for the heatsink, thermal paste (not an insulating pad).

The full purchase list with quantities and alternatives is in the review:
[components to purchase separately](hw_review_2026-11-06.md#purchase).

### 2. Hand-fit the parts JLCPCB doesn't place

| Part(s) | What | Source |
|---|---|---|
| C108, C109, C80, C81, C20, C68 | Bottom-side capacitors, see [Bottom-side parts](#bottom-side-parts-hand-soldered) | LCSC |
| L7–L14 | Output inductors: **one per leg**, either MA5172-AE (THT) or XGL1712-103MED (SMD) | Mouser |
| Heatsink | ATS-TI1OP-1099-C1-R1 with 2 × metal M3 screws from the bottom and thermal paste | Mouser / Digi-Key |
| R39/R40, R56 | DNP by default. Fit only for multi-board sync or target mode | LCSC |

### 3. Bring up and test

Follow the bring-up order in the review's
[HW tests and measurements](hw_review_2026-11-06.md#hw-tests):

1. **Before power:** bottom parts fitted, heatsink grounded, CN1 polarity checked.
2. **Digital side first:** power from USB-C (or 5 V on H2 pin 1) and flash the firmware.
3. **First PVDD:** current-limited bench supply at 20–24 V. Check all rails on the [test points](#test-points).
4. **Full 35 V:** inrush, PSU start-up, pop/click and output overshoot measurements.
5. **Audio:** THD+N, frequency response, inductor comparison.

---

## Hardware description

### IC overview

All ICs and other active parts on the main board, grouped by function. Sheet = schematic sheet the part is on (KiCad 10, V1.3).

| Ref | Part | Package | LCSC | Sheet | Function on this board |
|---|---|---|---|---|---|
| **Amplifier and control** | | | | | |
| U12 | TAS3251DKQR | HSSOP-56 (DKQ, PowerPAD on top) | C544648 | Amplifier | Stereo BTL Class-D amplifier with I²S input, DSP and DAC: DAC_OUT → RC filter → INA/INB power stage → SPK_OUT. Heatsink ATS-TI1OP-1099 on top |
| U6 | ESP32-S3-WROOM-1U-N8R8 | module, U.FL antenna | C2980300 | Microcontroler | Controller: TAS3251 and DSP board over I²C, power sequencing (ENABLE_12V, RESET_AMP, PVDD sense), Wi-Fi, LEDs |
| **Power** | | | | | |
| U1 | LMQ66430MC3RXBRQ1 | VQFN-14 2.6 × 2.6 | C19271903 | Power 12V DC | Buck, PVDD 35 V → +13.2V (2.2 MHz). Feeds U2 and the DSP board (CN6); GOOD_13.2V = power-good |
| U2 | TPS7A4701RGWR | VQFN-20 5 × 5 | C90084 | Power 12V DC | Low-noise LDO, +13.2V → 12V_GVDD (12.0 V by ANY-OUT pins), TAS3251 gate drive. Enabled by the ESP32 (ENABLE_12V) |
| U3 | LMQ66430MC3RXBRQ1 | VQFN-14 2.6 × 2.6 | C19271903 | Power 5V DC | Buck, PVDD 35 V → 5V_PVDD (5.02 V), then D5 → +5V |
| U4 | AP63203WU-7 | TSOT-26 | C780769 | Power 3.3V DC | Buck, +5V → 3.3V (fixed, 1.1 MHz): ESP32, TAS3251 DAC_DVDD |
| U5 | TPS7A2033PDBVR | SOT-23-5 | C2862740 | Power 3.3V DC | Ultra-low-noise LDO, +5V (via L15) → +3.3VA, TAS3251 DAC_AVDD only. ENABLE_3.3V from the ESP32 |
| **Protection** | | | | | |
| Q1 | E38P100KH | DFN-8 5 × 6 | C29781155 | Power 12V DC | P-FET reverse-polarity guard at CN1 (the only one: check + / − before connecting) |
| F1 | 0452005.MRL | SMD 6.1 × 2.6 | C66503 | Power 12V DC | 5 A slow-blow fuse in the PVDD input |
| D2 | SMCJ36A | SMC | C151282 | Power 12V DC | 36 V unidirectional TVS on PVDD |
| D1 | MMSZ15T1G | SOD-123 | C27754 | Power 12V DC | 15 V Zener, Q1 gate–source clamp (PVDD → Q1_G), keeps V_GS within the FET rating |
| D4 | USBLC6-2SC6 | SOT-23-6 | C2827654 | Microcontroler | ESD protection of the USB-C D+/D− lines and VBUS |
| **Power OR** | | | | | |
| D5 | SS34 | SMA | C8678 | Power 5V DC | Schottky, U3 output (5V_PVDD) → +5V |
| D3 | SS34 | SMA | C8678 | Microcontroler | Schottky, USB-C VBUS → +5V (programming without PVDD) |
| **Indicators** | | | | | |
| U8, U9 | SK9822 | 5 × 5 mm, 6-pin | C2829089 | Microcontroler | Chained RGB status LEDs, clock IO3 / data IO46 |
| LED1 | KT-0603R | 0603 | C2286 | Amplifier | Red, TAS3251 /FAULT (no firmware needed) |
| LED2 | KT-0603Y | 0603 | C2287 | Amplifier | Yellow, TAS3251 /CLIP_OTW (no firmware needed) |

> **Polarity (fixed in V1.3, 2026-12-22):** D3, D5, LED1 and LED2 had pad 1 on the wrong net for the LCSC parts. V1.3 now uses symbols, footprints and silk marks that agree with JLC's part models: cathode on +5V (D3/D5) and on TAS_FAULT/TAS_CLIP (LEDs). V1.0/V1.1 boards: check them with a meter, `tas/README.md` rework step A9. Details: [A31](hw_review_2026-11-06.md#open-items).

### Power supply

The supply is a multi-rail design. The noisy, high-current steps use 2.2 MHz bucks,
and the sensitive rails get an LDO after the buck.

```text
                 ┌─ U1 LMQ66430 buck ─→ +13.2V ─┬─ FB ─→ U2 TPS7A4701 LDO ─→ 12V_GVDD (TAS3251 gate drive)
                 │                              └─ CN6 ─→ DSP board (5–13.2 V input, own rails)
35 V PSU ─ F1 ─ Q1 ─→ PVDD ─┤
   (CN1)        (D2 TVS)    ├─ U3 LMQ66430 buck ─→ 5 V ─ D5 ─┐
                 │          │                                ├─→ +5V ─┬─ U4 AP63203 buck ─→ 3.3V (digital)
                 │   USB-C VBUS ─────────────────── D3 ──────┘        └─ L15 ─ U5 TPS7A2033 LDO ─→ +3.3VA (DAC analog)
                 └─→ TAS3251 PVDD (power stage), 3 × 2200 µF bulk
```

| Rail | Voltage | Source | Feeds |
|---|---|---|---|
| PVDD | 35 V | External PSU via F1, Q1 | TAS3251 output stage, both bucks |
| +13.2V | 13.2 V | U1 LMQ66430 buck | U2 LDO input (GOOD_13.2V = U1 power-good); DSP board via CN6 (≈ 0.15–0.25 A) |
| 12V_GVDD | 12.0 V | U2 TPS7A4701 LDO | TAS3251 GVDD_A/B. Enabled by the ESP32 (ENABLE_12V) |
| +5V (**≈ 4.6 V**) | 4.4–4.8 V | U3 buck 5.02 V (via D5) or USB-C (via D3) | 3.3 V buck, analog LDO, status LEDs, I²S connector |
| 3.3V | 3.3 V | U4 AP63203 buck | ESP32-S3, TAS3251 DAC_DVDD, ADAU1466 digital |
| +3.3VA | 3.3 V | U5 TPS7A2033 LDO | TAS3251 DAC_AVDD only |

#### External PVDD supply: Mean Well UHP-500-36

The recommended supply is the **Mean Well UHP-500-36**
([datasheet](Datasheets/UHP-500-spec.pdf)).

| Parameter | UHP-500-36 | Relevance to this board |
|---|---|---|
| Output | 36 V / 13.9 A, 500 W | The TAS3251 at full power (2 × 175 W into 4 Ω) draws about 400 W. Music averages far less |
| Voltage trim | 34.2–37.8 V | **Trim to 35 V**: the LMQ66430 bucks are rated 36 V max recommended input |
| Over-voltage protection | 39.6–46.8 V | Trips below the TAS3251 PVDD absolute maximum of 50 V |
| Overload | 110–140 %, hiccup mode | Short peaks are fine; the 6600 µF bulk covers bass transients |
| Rise time | 50 ms | Charging 6600 µF in 50 ms takes about 4.75 A (≈ 1.1 A²s), well below F1's derated ~12 A²s |
| Ripple | 360 mVpp at 60–75 kHz | Above the audio band; handled by the bulk caps and the TAS3251's PSRR |
| Cooling | Fanless, through its case | Silent |

Installation notes:

1. **Trim the output to about 35 V** with the SVR potentiometer. At exactly 36 V (±1 %)
   the bucks would have no margin. 35 V costs about 0.25 dB of maximum output.
2. **Mount it flat on the metal chassis floor.** Mean Well specifies the full rating on
   a 450 × 450 × 3 mm aluminium plate. At normal listening levels this hardly matters.
3. **F1 limits continuous power, not the PSU.** 5 A at 35 V allows about 175 W continuous.
   That's fine for music, but a full-power sine test will blow it. Use a temporary
   higher-rated fuse for such tests, or fit a 7–8 A slow-blow if sustained full power is needed.
4. **DC-OK relay (optional).** Versions with the DC-OK connector open a contact when the
   output drops. Wired to a spare ESP32 GPIO, it would give an early mains-off warning in
   addition to the PVDD sense.
5. **Still to verify on the bench:** the PSU starts cleanly into ~6600 µF (no hiccup).
   See [T7](hw_review_2026-11-06.md#hw-tests).

#### Buck converters U1 / U3: LMQ66430MC3RXBRQ1

Both bucks use the same part ([datasheet](Datasheets/lmq66430-q1.pdf), LMQ664x0-Q1,
SNVSBV1F; top marking **3MC3Q**).

| Code | Meaning |
|---|---|
| Q | Internal VIN bypass caps (pins 4/5 floating) and internal BOOT cap (pin 8 open) |
| 3 | 3 A |
| M | MODE/SYNC on pin 13 (no RT pin) |
| C | **2.2 MHz fixed** switching frequency |
| 3 | 3.3 V fixed output, used here as **adjustable** (the FB divider is detected at start-up) |
| RXB, Q1 | VQFN-14 (2.6 × 2.6 mm), automotive grade |

- **FPWM:** MODE/SYNC (pin 13) is tied to 3.3 V, so both bucks run at a constant 2.2 MHz
  with spread spectrum and no PFM bursts in the audio band.
- **Minimum on-time:** U3 (35 V → 5 V) runs at its minimum on-time and stretches its
  period to about 1.8–2.0 MHz. It still regulates. U1 is not affected.
- **Feedback** (V_FB = 1.0 V). The divider must satisfy 5 kΩ < R_FBT ∥ R_FBB ≤ 10 kΩ
  so the start-up detection picks adjustable mode:

| Buck | Output | R_FBT | R_FBB | R_FBT ∥ R_FBB | C_FF | L |
|---|---|---|---|---|---|---|
| U1 | 13.2 V | R3 100 kΩ | R6 8.2 kΩ | 7.6 kΩ | C1 **DNP** (10 nF on V1.0–V1.2: remove) | L2 10 µH |
| U3 | 5.02 V | R8 49.9 kΩ | R9 12.4 kΩ | 9.9 kΩ | C23 DNP | L4 4.7 µH |

TI lists no feed-forward cap at 2.2 MHz. If U1's load-step response turns out poor, fit
47 pF C0G for C1 (limit ≈ 180 pF).

- **Thermal:** each buck loses about 0.4–0.75 W (U1 ≈ 0.3 A, U3 ≈ 0.6 A), so the
  junction runs about 20–35 °C above the board. 6 (U1) and 7 (U3) GND vias around each IC
  tie the 2 oz F.Cu GND pour to the In1 GND plane. See
  [u1-u3-thermal-via-and-supply-review.md](u1-u3-thermal-via-and-supply-review.md) and
  [A33](hw_review_2026-11-06.md#pending) for the via-in-pad decision.

#### 12 V GVDD chain: U1 → TPS7A4701

A buck takes the large 35 V → 13.2 V step efficiently, and the TPS7A4701 (4 µVrms noise)
makes the final 13.2 V → 12.0 V. A ferrite bead (BLM31PG121SN1L) sits between them.
Output is set with ANY-OUT pins 5, 6, 9, 11 to GND: 1.4 + 6.4 + 3.2 + 0.8 + 0.2 = **12.0 V**.

The ESP32 enables the LDO (ENABLE_12V, IO38) only after it sees GOOD_13.2V (IO39).
R7 holds EN low by default, and R55 (10 kΩ in series) limits the current into EN if
3.3 V is present without 13.2 V.

> **Why two stages?** A linear regulator from 35 V to 12 V would dissipate over 1 W
> even at 50 mA in a small SMD package. Buck + LDO keeps losses low and the noise
> lower than a buck alone.

#### +5V rail (≈ 4.6 V) and USB-C power OR

U3 (5.02 V) and USB-C VBUS are OR-ed through SS34 Schottky diodes D5 and D3, so the
digital side runs from either. With USB-C only (programming), the TAS3251 power
stage stays unpowered. A 1 MΩ resistor discharges VBUS for clean hot-plugging.

The diode drop leaves the net called **+5V at about 4.6 V** (4.4–4.8 V from USB-C).
This is intentional: everything on it works at 4.6 V (AP63203 needs ≥ 3.8 V, TPS7A2033
≥ 3.45 V), and at 4.6 V the SK9822 LEDs still accept the ESP32's 3.3 V logic. Moving
U3's feedback after D5 was rejected because of start-up detection and stability risks
([P2-3](hw_review_2026-11-06.md#p2-3)).

**USB-C only** (programming): a PC port supplies 500 mA at 5 V, about 0.6 A at 3.3 V.
That powers the ESP32, but not the DSP board as well. Unplug the DSP board, or use a
USB-C charger that advertises ≥ 1.5 A.

#### 3.3 V rails

- **3.3V digital, U4 AP63203:** fixed 3.3 V, 2 A buck from +5V, always on (L5 6.8 µH,
  1.1 MHz). Feeds the ESP32-S3 and TAS3251 DAC_DVDD (~0.55 A peak). The DSP board would
  leave U4 with no margin, so it takes its power from **CN6** and makes its own
  rails. Since 2026-12-05 CN6 carries **+13.2V** (U1) instead of 5V_PVDD (U3): the DSP's load steps
  stay off the rail that feeds U4 and the DAC LDO, and U3 drops from ≈ 1 A to ≈ 0.5 A
  ([why](KiCADv10/DSP_Board/README.md#input-voltage-5132-v)) ([DSP board README](KiCADv10/DSP_Board/README.md#power), budget in
  [P2-10](hw_review_2026-11-06.md#p2-10)).
- **+3.3VA analog, U5 TPS7A2033:** ultra-low-noise LDO (7 µVrms) for TAS3251 DAC_AVDD
  only. From V1.3 it is fed through **L15** (600 Ω ferrite bead) with **C77** 10 µF on the
  +5V side, so switching noise on +5V doesn't reach the DAC. Enabled by default (100 kΩ
  pull-up); the ESP32 can turn it off via ENABLE_3.3V (IO40).
- **CN5 (JST XH 2-pin)** brings 3.3 V out for external boards.

### Protection

| Part | Function | Notes |
|---|---|---|
| F1 | 0452005.MRL, 5 A **slow-blow** | Survives the bulk-cap inrush at every switch-on with ~4× margin. [P0-4](hw_review_2026-11-06.md#p0-4) |
| Q1 | E38P100KH P-FET, reverse polarity | V1.3: drain to input, source to PVDD (correct). Blocks a reversed supply. [P0-6](hw_review_2026-11-06.md#p0-6) |
| D2 | SMCJ36A TVS | Absorbs fast spikes. Stand-off 36 V, above the 35.35 V worst-case supply. [P0-5](hw_review_2026-11-06.md#p0-5) |
| Power sequencing | Pull-downs on RESET_AMP / ENABLE_12V, PVDD sense | Keeps the power stage off until configured and shuts it down cleanly at mains-off. [P0-7](hw_review_2026-11-06.md#p0-7) |

> Q1 is the only reverse-polarity guard. Check the **+ / −** marking at CN1 before connecting.

### TAS3251 amplifier

#### Signal chain

```text
I²S (U11) ─→ TAS3251 DAC ─ DAC_OUT± ─ 499 Ω ─┬─ 1 nF C0G (diff) ─┬─ 10 µF ─→ SPK_IN± ─→ power stage ─ 10 µH + film caps ─→ speaker
                                              └─ 100 kΩ to AGND ──┘
```

The TAS3251 contains the DAC and the power stage, connected externally through a
small passive network (TI Figure 8-1). In V1.3 this network uses:

- **0.1 % / 25 ppm thin-film resistors** (R23–R30) for better leg matching.
- **C0G 1 nF** differential caps (C56/C63). Keep them C0G: they carry the full DAC swing.
- **10 µF 50 V X7R coupling caps** (C57–C60), placed next to the SPK_IN pins to keep the loop short.
- The whole chain is routed as **differential pairs** (net class Audio_Diff) over the AGND area, symmetrical for + and −.

#### Supply decoupling

Per TI's datasheet (SLASEG6C), checked pin by pin in [V1.3-4](hw_review_2026-11-06.md#v13-4):
1 µF at DAC_DVDD/DAC_AVDD, 100 nF at GVDD, 33 nF bootstrap caps, 1 µF X7R 100 V
at each PVDD pin (bottom side, directly under the pins), 3 × 2200 µF bulk on PVDD.

#### PWM frequency: FREQ_ADJ resistor

The PWM switching frequency is set by a resistor from FREQ_ADJ (pin 18) to GND
(SLASEG6C §7.3.9). From V1.3 the jumper header U13 is gone. There are two 0603
positions directly behind pin 18:

- **R38**, FREQ_ADJ to GND, fitted with **10 kΩ = 600 kHz** (default, the highest).
- **R56**, FREQ_ADJ to 3.3 V, 0 Ω, DNP. Fit it (and remove R38) only for target/slave mode.

| R38 | Switching frequency | LCSC (1 %, 0603) |
|---|---|---|
| 10 kΩ | **600 kHz** (default) | C25804 |
| 20 kΩ | 500 kHz | C4184 |
| 30 kΩ | 450 kHz | C22984 |
| removed, R56 = 0 Ω | Target mode (external sync via H3) | C21189 |

Change it only with the board unpowered, or at least with RESET_AMP low.
OSC_IOM/OSC_IOP (pins 19/20) reach H3 through R39/R40 (22 Ω, **DNP**). Fit them only
when syncing several boards.

V1.0/V1.1 boards still have header U13: pairs 3-4 / 5-6 / 7-8 = 10 / 20 / 30 kΩ,
pair 1-2 = 3.3 V. Earlier versions of this README listed 768 / 576 / 384 kHz.
The datasheet gives 600 / 500 / 450 kHz.

#### Output filter

- **Inductors:** each leg has two alternative footprints. L7/L9/L11/L13 = Coilcraft
  XGL1712-103MED (SMD), L8/L10/L12/L14 = MA5172-AE (THT toroid, made for TI's class-D
  EVMs). **Fit only one per leg.** The plan is to keep MA5172-AE after a listening and
  distortion comparison ([P1-1](hw_review_2026-11-06.md#p1-1)).
- **Capacitors:** Jimson MKP (polypropylene) film caps. Never use PET/MKT here. **All are
  fitted:** 1 nF + 680 nF + 150 nF + 220 nF = **1.051 µF per leg** to GND.
- **Test plan:** first with **10 µH** (f₀ ≈ 49 kHz; −0.4 dB at 20 kHz into 4 Ω, +1 dB into 8 Ω),
  then possibly with the **7 µH MA5173-AE** (f₀ ≈ 59 kHz). The calculated response for each
  combination is in [P2-6](hw_review_2026-11-06.md#p2-6).

#### Grounding

In1 is one GND plane over the whole board with a single **AGND** zone (priority 1) around U12,
joined to GND only through **R49** (0 Ω, its AGND pad is inside the zone, its GND pad outside).
AGND covers the analog DAC side of the TAS3251, everything else is GND:

| AGND part | Covers |
|---|---|
| Top left of U12 | DAC_OUT pins 1–4 (outward staircase) and the RC filter R23–R30, C56, C63, TP8; each 100 k has its own AGND via |
| Left of U12, x 108.5–118.9 / 116.2 | The four DAC_FILT columns and C57–C60 (DAC_FILT → INA±/INB±) |
| Under the end of U12 (pins 1–4 and 55/56) | Joins left and right, so the filter's return closes at AGND pin 55 |
| Top right of U12 | AGND pin 55 / +3.3VA pin 56 references (C61, C62) and the analog LDO U5 with C42, C43, TP7, R49 |

Kept on GND on purpose:

- **Charge pump** pins 5–8 with C64–C66, plus C67, C71, C69/C21: the AGND edge runs between pin 4 and pin 5
  (y 78.48 under the pin stubs, y 76.9 left of x 123.4) and leaves these parts and their GND vias on GND.
- **INA±/INB± at the pins** (15/16, 25/26): they are inputs of the power stage, which is referenced to
  GND (pins 13/14/22, C80 AVDD and C81 C_START to GND). C57–C60 are the boundary; route each pair coupled
  and cross the AGND → GND edge once, straight ([A2](hw_review_2026-11-06.md#open-items)): INA± at x 118.9,
  INB± at x 116.2. R36, R38–R40, C78, TP21 and C68 stay on GND (A4); C20 (GVDD bulk, B.Cu) sits below the
  INB pair on the In2 GVDD feed, outside the AGND area. Placement, routing and this outline come from
  `KiCADv10/tools/tas_left_layout.py`.
- **SDA/SCL** pins 53/54, C77/L15 on the +5V side of U5, and the heatsink screw pads.

Every AGND pad needs its own via into the zone (A5); until then DRC reports the zone as isolated copper.
If the bench shows hum or DAC noise, the first experiment is to merge AGND into GND
([V1.3-4 #4](hw_review_2026-11-06.md#v13-4-f4), test T10).

**GND pours around the regulators.** Each switcher and the 12 V LDO get a local GND pour on
**F.Cu and B.Cu**, stitched to the In1 GND plane, as their datasheets ask (short input-cap → GND loop,
ground plane on an inner layer, copper and vias for heat):

| Zone (F.Cu / B.Cu) | Area (x, y in mm) | Covers | GND vias (0.82/0.3) |
|---|---|---|---|
| `GND_BUCK_U1` | 93.5–142.5, 117.5–132.3 | U1 LMQ66430 (+13.2V): C2/C3/C6/C7 + C5 input, C8 (VCC), L2, R3/R6/C1 FB, C15 | 7 at the input caps and C8, plus 6 under the GND pads of output caps C9–C14 (load return goes to In1 at the caps, not through the input loop) |
| `GND_BUCK_U3` | 115.8–138.9, 27.0–43.0 | U3 LMQ66430 (5V_PVDD): C25–C28 input, C29 (VCC), L4, R8/R9/C23 FB, C36, CN8 pin 1 | 8, at the input caps, C29, C36 |
| `GND_BUCK_U4` | 87.3–107.0, 59.0–74.0 | U4 AP63203 (3.3V): C110/C38/C44 input, L5, C39, C41, C79, C37 | 7, two at GND pin 4, input caps, output caps C39/C41/C79 |
| `GND_LDO_U2` | 101.0–112.8, 106.6–115.4 | U2 TPS7A4701 (12V_GVDD): C22 input, C17 output, C16 NR, R55/R7 EN | 4 thermal vias in the exposed pad (2 × 2, 1.2 mm), 4 at C17/C22/C16 |

- **Pad connection:** the pours use **thermal reliefs** (0.3 mm gap, 4 × 0.5 mm spokes) for the passives,
  so 0402/0603 parts don't tombstone and the 1206/1210 caps reflow evenly against the 2 oz copper.
  The IC ground pads are connected **solid** with a pad override (`zone_connect` = solid): U1/U3 pins 6 and 15
  (exposed pad), U4 pin 4, U2 pins 5, 6, 7, 9, 11 and 21 (exposed pad), so heat leaves the regulators.
  "Update footprints from library" would reset these overrides; set them again afterwards.
- **U6 (ESP32-S3-WROOM-1U):** this is the U.FL version with an external antenna, so it needs no antenna keep-out.
  Espressif asks for solid ground under the module instead. `GND_U6` (F.Cu only, 83.5–98.85 × 26.5–44.35) fills the area
  inside the pad ring and reaches pins 1 and 40. 33 tented GND vias (0.82/0.3) go to In1:
  - 4 in the gaps of the 3 × 3 EPAD (pin 41)
  - 12 in a ring around the EPAD
  - 17 along the inside of the pad ring.

  U6 pins 1, 40 and 41 connect solid. Keep F.Cu under the module free of tracks; the signals leave outwards from the pins.
  The module sits on the top board edge, so the U.FL cable has room.
- **C17 (U2 output) and C105 (+5V bulk):** each GND pad has a 0.6 mm track to a GND via. C17 sits outside the
  smaller `GND_LDO_U2` zone.
- **U5 (TPS7A2033, +3.3VA) has no GND pour:** its ground is **AGND** and it sits in the In1 AGND zone.
  A GND pour around it would join AGND to GND beside R49.
- **LMQ66430 pins 13/14 (MODE/SYNC, PG):** the VQFN-14 pads are 0.25 mm wide at 0.5 mm pitch, and a track
  leaving pin 14 or 13 is only 0.23 mm from the EN/VIN (pin 1) and NC (pin 12) corner pads, below the Power
  netclass 0.25 mm. `NeatAmp.kicad_dru` rule *LMQ66430 fine pitch (U1, U3)* allows the JLC 2 oz limit
  (0.16 mm) inside U1/U3's courtyard. Route both pins with a **0.18–0.2 mm** neck and widen outside the package.
  U1 is routed this way: R1 (PG pull-up) sits right above pin 14, and the 3.3V track from pin 13 jogs out to x 112.4,
  keeping the Power-class 0.25 mm from R1 pad 1. The main board DRC now shows **0 violations**. For what is
  still unrouted, see *Layout status* below.

**Power and switch-node pours (F.Cu, priority 1, above the GND pours).**

| Zone | Net | Connects | Notes |
|---|---|---|---|
| `PVDDLMQ_U1_IN` | PVDDLMQ | C6/C7/C2/C3 input pads → U1 VIN (pin 3) and EN (pin 1) | Short, wide input loop; also ties EN to VIN |
| `PVDDLMQ_U3_IN` | PVDDLMQ | C25–C28 input pads → U3 VIN (pin 3) and EN (pin 1) | Keeps clear of MH5 and NC pins 2/4/5 |
| `SW_U1` | Net-(U1-SW) | U1 pin 7 → L2 pin 2 | Short and wide but small (EMI); the 0.25 mm neck stays at the pin |
| `SW_U3` | Net-(U3-SW) | U3 pin 7 → L4 pin 2 | Same as `SW_U1` |
| `P13V2_CN6` | +13.2V | L2 pin 1 / C15 → TP2 → CN6 pins 1/2 | ~3 mm strip; passes above MH6, keeps clear of C5/R4 |
| `GND_CN6` | GND | CN6 pins 3/4 | 3 GND vias to In1 just above the pins |
| `U2_IN_POUR` | U2_IN | L3 pin 1 → C22 → U2 IN (pins 15, 16) | Stays under the NR track and leaves C22's GND pad its spokes |
| `GVDD_U2_OUT` | 12V_GVDD | U2 OUT (pins 1, 20) and SENSE (pin 3) → C17 | C18/C19 stay on the 1 mm track |
| `PVDD_Q1_S` (F.Cu) | PVDD | Q1 source pins 1–3, TP1, D1 | Solid; 6 vias to B.Cu |
| `PVDD_Q1_C4_BOT` (B.Cu, 75.5–93 × 111.8–134.4) | PVDD | Q1 source vias → C4 (+ In2 PVDD through C4's THT pads) | On F.Cu the Q1 drain (EP, F1 feed) and gate lie between the source and C4, so the full PVDD current (≤ 5 A) crosses on B.Cu, which was empty here; 7 PVDD vias ring C4+ (F.Cu ↔ In2 PVDD ↔ B.Cu) and 7 GND vias ring C4− (F.Cu ↔ In1 GND) |
| `Q1_DRAIN` (F.Cu, 74.3–83.4 × 124.6–141.7, L-shaped) | Q1_D | F1 pad 2 → Q1 drain pins 5–8 + EP | Carries the full input current (≤ 5 A) from F1 to Q1 in place of the 1 mm track alone; Q1 EP is solid so the pour also spreads Q1's heat; F1 pad 2 has thermal relief for hand soldering |
| `CN1_P1_IN` (F.Cu, 74–84.2 × 142.25–147.2) | CN1_P1 | CN1 pin 1 → F1 pad 1 | 12 V input path (≤ 5 A) as a pour instead of the 1 mm track alone; CN1 (THT) and F1 pad 1 on thermal relief (1.0 mm spokes) for soldering |

- **U2 pins 1, 3, 15, 16 and 20**, the **U1/U3 VIN and EN pads (pins 1 and 3)** and TP2 are connected **solid** (pad override). Thermal spokes don't fit
  on the 0.25 mm pins or the 1 mm test pad. Set them again after "Update footprints from library".
- **CN6 is fed from L2 pin 1 / C15, next to C9**, which is the start of the output cap bank C9–C14. All of these are within
  about 3 mm, so the ripple there is the same as at C9. Don't feed CN6 from C14 at the far end of the bank.
  L3 (feeding U2) and the FB divider R3/C1 stay on their own tracks.
- C15 pad 2 is tied to L2 pin 1 with a 0.5 mm track. Before this it was not connected.
- **Output cap GND vias:** C18/C19 (U2) and C30–C35 (U3, 5V_PVDD) each have one GND via to In1, joined to the
  GND pad by a 0.6 mm track, since these caps sit outside the local GND pours. The 5V_PVDD chain
  L4 pin 1 → C30…C35 → D5 is routed with 1 mm tracks. U3's FB divider (R8/R9/C23) senses at C30, and C36 sits
  next to L4 pin 1 with its own GND via.
- **U2 output (TPS7A4701):** ANY-OUT pins 5 (6.4 V), 6 (3.2 V), 9 (0.8 V) and 11 (0.2 V) go to GND, and 1.4 V + 10.6 V = **12.0 V**.

**U12 output stage (pins 33–42), after TAS3251 datasheet Figure 8-5, adapted to 4 layers.** The pins run G42, A+41,
P40, A−39, G38, G37, B+36, P35, B−34, G33 at 0.635 mm pitch. A 0.82 mm via fits only next to every second pin,
so the speaker outputs stay on F.Cu with no via in the speaker path. PVDD drops to In2 through vias.

- **F.Cu lanes, top to bottom:** `OUTA+_POUR` → up at x 166.8–169.5 to L7/L8; `PVDD_U12_A`; `OUTA-_POUR` → up at
  x 170.1–173.7 into L9's pad; `OUTB+_POUR` → down at x 170.7–174.4 into L11's pad; `PVDD_U12_B`; `OUTB-_POUR` → down at
  x 166.8–169.5 to L13/L14. All are solid. Priorities: PVDD 9/8 > A− 7 > B+ 6 > A+ 5 > B− 4, so each lane gets
  its clearance from the one above. The necks at the pins are 0.3–0.6 mm wide and widen to 3.4 mm (all four lanes) from x ≈ 147.
  The A+ / B− outlines (mirror images) come from `KiCADv10/tools/out_lane_pours.py`: 45° steps round the C72/C82 BST pads
  and the SDOUT via, and 45° chamfers where the lane turns into its riser.
- **PVDD:** C108/C109 (1 µF, B.Cu, under pins 40/35) go by a 0.6 mm B.Cu track to a PVDD via in each PVDD lane,
  with PVDD vias to In2. **C85/C74 (1 µF)** sit right after the pins (centre x ≈ 144.8, turned ±22.8° along the
  widening PVDD area). The PVDD pad is ~5 mm from pins 40/35, and the GND pad has its own via to In1 next to it, so the
  high-frequency loop pin → C → In1 → GND pins is a few mm. C84/C86 (lane A) and C75/C76 (lane B) sit further out in the
  PVDD lanes, each with its own GND via.
- **GND pins 42/38/37/33:** `GND_U12_OUT` (F.Cu, under the package body, x 131.6–135.35) with 4 GND vias, two of
  them in the GND pads of C108/C109. They connect inwards; nothing goes out to the right.
- **Bootstrap:** C72 (BST_A+) and C82 (BST_B−) sit right at pins 44/31, with their output pad on the A+ / B− lane.
  BST_A− and BST_B+ have to cross an output lane (the pairs 44–41 / 43–39 interleave). They go via (137.95, 84.82) /
  (137.95, 91.198) and a B.Cu track to C73/C83, which sit inside the A− / B+ lane at x 150.5 (BST pad on its own via).
- **Bulk caps and inductors:** C54/C55 (2200 µF, Ø18 mm) sit at x 159, as close to the heatsink outline (x 149.4) as
  their courtyard allows. The inductor column L7–L14 is moved 3.9 mm left, up to the cap courtyards, which shortens
  every output lane by 3.9 mm. The A+/B− risers pass between the cap pads and the inductors, right of D5/C35/C104.
  The DRC exclusions for the overlapping alternative inductor footprints (L7/L8 … L13/L14) are shifted with them.
  The output filter caps (C89–C91, C93–C95, C97–C99, C101–C103) are moved 3.0 mm left with them. This leaves
  5.1 mm from the SMD inductor's outer pad to the filter cap courtyard (4.2 mm before) for the soldering iron.
  CN2/CN3, their 0402 caps and the mounting holes MH1/MH4 moved left by 3 mm together with the right board edge
  (x 227.16 → 224.16), so the board is 3 mm narrower. The GND zone on In2 now starts at x 168.4, so it lies under the whole
  inductor column (the In2 PVDD zones end at x 168.0). The In1/In2 GND zones follow the new edge.
- Pins 45–51 (MUTE, ADR, I²S) still need room to fan out above C72: the A+ pour starts at y 83.25, x ≥ 140.

**3.3V distribution on In2 (`3V3_LANE_*`).** The 3.3V rail has many small loads all over the board, so it runs as
about 2 mm wide **lanes on In2**, not as a plane. The lanes use only the free parts of In2, so they never cross
the PVDD zones or sit under the In1 AGND area. They connect solid, and each overlapping lane rectangle has its own priority.

- **Source:** U4 output, with 2 vias on the L5 → C39 track. A via at C41 also ties U4 FB (pin 1) to the rail.
- **Trunk:** y 57–59 from the left edge to R10. A left lane at x 71–73 serves CN4, CN12 and CN7, the U6 pin 2 /
  C49 / C50 group and R52. A bottom lane at y 117–119 serves R1 (U1 PG/MODE) and R44.
- **Branches:** CN10 and CN5, R50 / U3 pin 13, R51, TP5.
- **TAS (U12):** a corridor at x 100–102 and y 94.5–96.5 runs round the AGND area to the left of the TAS
  (pin 9 via C67, C68, R56).
- **Top edge of the PVDD zone (y 78.6–82):** a strip serves U12 pin 52 (via under the package body, clear of the
  I²S/I²C escape) and R21/R22. PVDD loses a 3 mm strip there, with no PVDD parts in it.

**I²S return plane on In2 (`GND_I2S_IN2`, 2026-12-14).** MCLK, SCLK, SDIN and LRCK run on B.Cu from the CN8 series
resistors (vias at y ≈ 38) down x 142.6–150.8 and then diagonally to the vias next to U12 (y 80–82). B.Cu's
neighbour is In2, not the In1 GND plane, so the bundle gets its own GND zone on In2:

- **Outline:** x 133–168.6 from the top edge down to y 69.75, where it overlaps the In2 GND column at x ≥ 168.4 and fills
  as one island with it. Below that it narrows to x 136–148.25 down to y 78.55, so it stays clear of the PVDD zones
  (priorities 4 and 10) and `3V3_LANE_tas_top`.
- **Priority 3:** lower than every PVDD zone and 3V3 lane, so those keep their copper and the GND zone clears round
  them, e.g. the trunk end at x 137.4.
- **Uncovered part:** the last ~3 mm of the diagonals before the U12 vias lie over In2 PVDD.
- **Stitching:** 7 GND vias (0.82/0.3) along the bundle tie the zone to In1 GND at (152.3, 40.5), (141.1, 55.0),
  (145.1, 55.0), (152.3, 55.0), (146.4, 66.0), (152.3, 66.0) and (146.9, 76.5). That last one is just right of the In1
  AGND zone, so it lands on GND. The zone also picks up the existing GND vias and THT GND pads in the area.
- **I²S vias at U12:** the four F.Cu → B.Cu vias sat on a 0.92 mm pitch, leaving 0.10 mm between neighbours. They now
  zigzag: MCLK (137.9, 80.1) and SDIN (139.2, 81.4) stay put, while SCLK → (139.0, 80.3) and LRCK → (140.4, 81.5) slide
  0.4 mm up their own B.Cu diagonals, which simply get shorter. Centres are now ≥ 1.1 mm apart (0.82 mm via + 0.2 mm).

**Output LC filter pours (2026-12-15).** Inductor pin 2 → film caps → CN2/CN3 is copper pour on **both F.Cu and B.Cu**,
with no tracks. The outlines are made by `KiCADv10/tools/lc_filter_pours.py`; re-running it replaces them.

- **Zones:** each zone sits on both layers, with 0.25 mm clearance and *solid* pad connection, so there are no thermal
  spokes in the current path.
  - `LC_A+`, `LC_A-`, `LC_B+`, `LC_B-` (priority 2) start at x 179, about 5 mm right of the inductor pin-1
    switching pads, and run to the board edge.
  - `LC_GND_A` (y 49.6–72.1) and `LC_GND_B` (y 104.9–127.1) (priority 1) span x 187.5 to the edge.
- **Why fingers:** on each leg the cap signal pads are at the outer edge and the GND pads face the middle. The
  connector pins (CN2 58.4/63.5, CN3 113.4/118.5) sit inside that middle GND band. So each signal pour sends a
  7.5 mm finger (x 209.9–217.4) across the band to its pin and to its 0402 HF cap (C88/C92/C96/C100).
  - The + and − fingers are 0.6 mm apart, so no GND sliver can fill between them.
  - The fingers cut a GND island off on the right (C91/C88/C92/C95, and C99/C96/C100/C103). It holds THT cap pads,
    so it is tied to In1/In2 GND through their barrels; no extra GND vias are needed.
- **Stitching vias:** 8 Speaker vias (1.016/0.508) per leg in two columns at x 187.4/189.0, beside the SMD inductor
  (XGL1712) pad 2. They let B.Cu share the current when the SMD inductor is fitted; the THT MA5172 pads join the
  layers by themselves. The THT cap and connector pads already join F.Cu and B.Cu, so they have no extra vias around them.
- **DRC:** no new violations. Unconnected items 114 → 90: all 20 A±/B± items and the 4 HF-cap GND pads are now joined.

**Inductor input side and PVDD bulk caps (2026-12-15).** Same script, plus `tools/bulk_cap_pours.py`. Shared
zone/via code is in `tools/pourlib.py`.

- **Inductor pin 1 (OUTx), SMD or THT:** before this, pin 1 was fed only by the F.Cu `OUTx_POUR` zones. OUTA+/OUTB− came
  in through a 2.7 × ~35 mm strip at x 166.8–169.5, and OUTA−/OUTB+ touched only the end (≈1 mm) of the SMD pad. Now:
  - `L_IN_<leg>_F` (F.Cu, priority 10) covers SMD pad 1 plus 2 mm to its right, with 6 vias at x 175.3 beside the pad.
  - `L_IN_<leg>_B` (B.Cu, priority 2) runs from the F.Cu feed to under the inductor and takes in the THT pin 1.
  - OUTA+/OUTB− B.Cu are 5.5 mm strips parallel to the F.Cu strips, stitched every 3.5 mm at x 168.15.
    OUTA−/OUTB+ get 5 stitching vias each where their F.Cu feeds reach the pad.
- **C54/C55 (2200 µF):** each pin used to reach its plane only through four 0.25 mm thermal spokes on inner copper,
  with nothing on the outer layers.
  - B.Cu `C54_GND_B`, `C54_PVDD_B`, `C55_PVDD_B` and `C55_GND_B` are solid islands, x 152.5–163.
  - Each pin has a ring of 7 Power vias (1.016/0.508) at ~2.5 mm into In2 PVDD or In1/In2 GND. Vias join the planes
    solidly, so this bypasses the spokes, and the pins solder like before.
  - In2 had no copper under C55's GND pin (x 140–169, y 107–124.7). `GND_C55_IN2` (priority 1) fills that gap and joins
    the In2 GND below and to the right. KiCad puts no thermal spokes from it to the C55 pin; its ring vias provide the joint.
- **DRC:** no new violations; unconnected items unchanged (90).

**CN1 GND return (2026-12-15, `tools/cn1_gnd_pours.py`).** CN1 pin 2 carries the whole board's supply return (F1 = 5 A).
It used to have only the 0.38 mm R5 track on F.Cu, plus 4 × 0.25 mm spokes on each of In1/In2.

- **`CN1_GND_B` (B.Cu, solid, x 84.4–97.2):** reaches CN6's GND pins too. 6 Power vias (1.016/0.508) sit ~2.5 mm
  around the pin, into In1/In2 GND. There is no via on the left, toward pin 1 and `CN1_P1_IN`.
- **`CN1_GND_F` (F.Cu, priority 2, x 84.6–92.6 below R5/L1):** 1.0 mm thermal spokes, like `CN1_P1_IN` on pin 1, so the
  screw terminal still solders. It merges with `GND_CN6`.
- **Pin 1 (CN1_P1):** unchanged. A short ~5 mm wide F.Cu pour to the SMD fuse F1 on 4 × 1.0 mm spokes is ample for 5 A,
  and B.Cu would only take a via detour.
- **DRC:** no new violations; unconnected items unchanged (89).

**Layout status (main PCB, 2026-12-13).** DRC: 0 violations.

- **Routed:**
  - **U1 (+13.2V):** CN6, L3 → U2.
  - **U2 (12V_GVDD).**
  - **U3 (5V_PVDD):** VCC, FB, PG/3.3V, D5 → +5V → C105 → CN8.
  - **U4 (3.3V):** +5V input caps, SW, BST, L5 → C39 → C79 → C40; 3.3V distribution on In2.
  - **U6:** decoupling C49/C50, IO4–IO7.
  - **CN14 USB-C:** CC1/CC2 → R13/R12, both VBUS pads, the shell (B.Cu) and both D+/D− pairs → D4.
    - **D+/D− pairs:** the 16-pin receptacle interleaves them (B7 DN, A6 DP, A7 DN, B6 DP), so both pairs
      join on F.Cu without vias. DN uses a loop behind the pads, under the body, and DP a loop in front of the pads.
    - **D4 channels swapped in the schematic (2026-12-13):** pins 1/6 are on the DN/USBD− line and pins 3/4 on
      DP/USBD+. The USBLC6 channels are identical, and this order matches the order of the D+/D− pairs on both sides.
    - **VBUS A4B9:** reaches B4A9 through two vias under the connector body and B.Cu.
    - **USBD+/USBD−:** D4 pins 4/6 → R15/R16 → U6 IO20/IO19 as an F.Cu pair (0.254/0.2 mm, no vias) over In1 GND.
      Lengths are 43.9 / 41.9 mm. ESP32-S3 USB is Full-Speed only, so neither the 2 mm difference nor the impedance matters.
    - **`NeatAmp.kicad_dru` rule *USB-C CN14 fine pitch*:** allows 0.16 mm against CN14's pads. CC2 (B5) is only
      0.2 mm from VBUS (B4A9) by footprint design.
- **Open:**
  - R43, R46, R47 (3.3V pull-ups over the TAS PVDD area) need short F.Cu tracks to the 3.3V lane.
  - U4 +5V input is not yet joined to the +5V rail. TP5 is not connected.
  - U6 EN: pin 3 → C48/R52, C48 GND (needs a GND via), R52 to 3.3V.
  - U6 IO8–IO18, IO0–IO2, IO38–IO46, UART, I²C and the remaining signals.

#### Heatsink

**ATS-TI1OP-1099-C1-R1** (78 × 36 × 36.5 mm, ~1.6–2.2 °C/W with airflow), designed for
TI's TAS3251EVM. It is screwed on from the bottom with two **metal** M3 screws into
plated holes on GND, so the heatsink is bonded to board ground as TI requires. Use
thermal paste, not an insulating pad. Nothing taller than 2.5 mm sits under it, and
nothing under its feet ([V1.3-1](hw_review_2026-11-06.md#v13-1)).

#### Test points

V1.3 keeps 14 of the original 30 test points (TP23 dropped) (bare 1 mm pads), all useful ones
reachable with the heatsink fitted.

| Priority | TP | Net | Reachable with heatsink |
|---|---|---|---|
| Must | TP1 | PVDD | yes |
| Must | TP2 | +13.2V | yes |
| Must | TP3 | 12V_GVDD (expect 12.0 V) | yes (moved next to U2 in V1.3) |
| Must | TP4 | +5V (expect ~4.6 V) | yes |
| Must | TP5 | 3.3V | yes |
| Must | TP6 | GND | yes |
| Must | TP8 | AGND | yes |
| Useful | TP13 | 5 V buck power-good (U3 PG) | yes |
| Useful | TP14–TP17 | I²S at U12 (MCLK, SCLK, SDIN, LRCK) | yes |
| Heatsink off | TP7 | +3.3VA | no |
| Heatsink off | TP21 | OC_ADJ | no |

Removed in V1.3 (they still exist on V1.0–V1.2 boards). Probe here instead:

| Old TP | Net | Probe instead |
|---|---|---|
| TP9 | ESP32 EN | SW1 pin 2 pad |
| TP10 / TP11 | TXD / RXD | H2 pin 3 / pin 5 |
| TP12 | IO10 (SW2) | SW2 pin 1 pad |
| TP18 | 12V_GVDD | TP3 |
| TP19 | TAS_MUTE | U14 pin 2 |
| TP20 / TP22 / TP24 / TP26 | OUTA+ / OUTA− / OUTB+ / OUTB− | output inductor THT pads |
| TP25 | U12 AVDD | C80 pad on the bottom side |
| TP27 | 5 V buck output (before D5) | C31–C35 pads |
| TP28 / TP29 | TAS_FAULT / TAS_RESET | U14 pin 8 / pin 6 |
| TP30 | PVDDLMQ | C2–C7 pads |

### ESP32-S3 controller

The ESP32-S3-WROOM-1U-N8R8 (8 MB flash, 8 MB Octal PSRAM) configures the TAS3251,
sequences the power rails, monitors faults and PVDD, and drives the status LEDs.
Wi-Fi control (e.g. Home Assistant) is planned. Firmware setup, build and
architecture: [tas/README.md](tas/README.md).

#### Interface to the TAS3251 (V1.3)

All runtime control is over I²C (400 kHz). The bus is shared with the ADAU1466 when fitted.

| Signal | ESP32-S3 | TAS3251 pin | Default (pull resistor) |
|---|---|---|---|
| SDA | **IO47** | 54 | R21 6.8 kΩ pull-up |
| SCL | **IO21** | 53 | R22 6.8 kΩ pull-up |
| RESET_AMP | IO42 (via U14 5-6) | 27, active low | R45 10 kΩ **pull-down**: in reset until the firmware releases it |
| DAC_MUTE | IO1 (via U14 1-2) | 45, active low | R35 10 kΩ pull-down: muted |
| /FAULT | IO41 (via U14 7-8) | 28, open drain | 10 kΩ pull-up, falling-edge IRQ, red LED |
| /CLIP_OTW | IO2 (via U14 3-4) | 29, open drain | 10 kΩ pull-up, falling-edge IRQ, yellow LED |
| ADR | **IO13** (via H2 13-14) | 46 | 10 kΩ pull-down |
| ENABLE_12V | IO38 (via U15 7-8) | — (U2 EN) | R7 100 kΩ **pull-down**: GVDD off |
| GOOD_13.2V | IO39 (via U15 5-6) | — (U1 PG) | |
| ENABLE_3.3V | IO40 (via U15 3-4) | — (U5 EN) | 100 kΩ pull-up: analog 3.3 V on |
| PVDD_SENSE | **IO8** (ADC1_CH7) | — | R53 100 kΩ / R54 6.8 kΩ / C70 100 nF: 35 V → 2.23 V |

With a U14/U15 shunt removed, the corresponding line falls back to its default.
On V1.3 that means **the amplifier stays off**, which is the safe state.

**I²C address.** ADR low: 8-bit 0x90 (7-bit 0x48); ADR high: 0x92 (0x49). This is what
the firmware uses (`tas/main/tas3251.cpp`). The datasheet check in the review noted 0x4A
for ADR low. Confirm with an I²C scan at bring-up ([T13](hw_review_2026-11-06.md#hw-tests)).

#### What the ESP32-S3 controls via I²C

| Function | Register | Notes |
|---|---|---|
| Power on/off | B0-P0-R2 | Startup/shutdown sequence |
| Volume (per channel) | B0-P0-R61/R62 | 0.5 dB steps, −103 dB to +24 dB |
| Soft mute | B0-P0-R3 | Or via the DAC_MUTE pin |
| EQ / crossover biquads | Book 0x8C pages | 15 biquads per channel |
| Safeload (atomic update) | B0x8C-P5-R7C | Write 5 coefficients, then set the flag to 0x01 |
| Fault status | B0-P0-R94/R95 | OC, UV, OTE, clock error. Read after a /FAULT IRQ |
| Volume ramp speed | B0-P0-R64 | Used for pop-free mute and unmute |

#### Power-up and power-down sequence (V1.3)

```text
Mains on
  → PSU ramps PVDD → U1 (13.2 V) and U3 (5 V) start → U4 3.3 V → ESP32 boots
     (meanwhile: RESET_AMP low, ENABLE_12V low, DAC_MUTE low by hardware → silent)
  → ESP32 waits for GOOD_13.2V and PVDD ≥ 33 V (IO8)
  → ENABLE_12V high → 12V_GVDD up
  → wait 100–240 ms after DVDD before the first I²C access
  → I²S source running
  → RESET_AMP released → configuration written over I²C (volume, EQ, crossover)
  → DAC_MUTE high, volume ramps up → ready

Mains off (PVDD monitored every ≤ 1 ms)
  → PVDD < ~30 V: fast volume ramp down → DAC_MUTE low → RESET_AMP low → ENABLE_12V low
  → latched; restart only after PVDD > 33 V for ≥ 500 ms
```

The hardware for this is complete in V1.3. In the firmware, the switch-on part exists.
The PVDD threshold, the switch-off path and the new V1.3 pin map are still open
([A17–A19](hw_review_2026-11-06.md#pending)). The same shutdown path should also run on
/FAULT and before any software reset or OTA reboot.

#### Fault handling

Implemented in `tas::SystemController` (see the
[firmware README](tas/README.md#status-led-u8u9)):

1. /FAULT → interrupt → read B0-P0-R94/R95, re-assert DAC_MUTE, drop to a low volume. **Implemented.**
2. Over-temperature: wait for recovery, then toggle RESET_AMP. **Not implemented yet** (`TODO` in `SystemController::handleFault()`).
3. /CLIP_OTW (non-latching): logged only.
4. Fault reporting over Wi-Fi/MQTT: **not implemented yet.**

#### Indicators

| LED | Colour | Driven by |
|---|---|---|
| D_FAULT (LED1) | Red | /FAULT directly through 560 Ω. Works without firmware |
| D_CLIP (LED2) | Yellow (V1.3) | /CLIP_OTW directly through 560 Ω. Works without firmware |
| U8, U9 | SK9822 RGB, chained | ESP32: data IO46, clock IO3 on V1.3 (IO8/IO9 on V1.2 and reworked V1.0/V1.1). Colour scheme in the [firmware README](tas/README.md#status-led-u8u9) |

SW1 resets the ESP32. SW2 is a user button on IO10 (planned use: soft-off).

#### ESP32-S3 pin map

The V1.3 column comes from the KiCad 10 netlist. **Bold** marks a change from V1.2.
The detailed per-pin table is in the review ([pin map](hw_review_2026-11-06.md#pin-map)).

| GPIO | Module pin | V1.3 | V1.0/V1.1 (after rework) |
|---|---|---|---|
| IO0 | 27 | **H2-8 (BOOT: jumper to H2-7 GND)** | SDA |
| IO1 | 39 | DAC_MUTE (U14 1-2) | same |
| IO2 | 38 | /CLIP_OTW (U14 3-4) | same |
| IO3 | 15 | **SK9822 clock** (R17) | H2-4 |
| IO4–IO7 | 4–7 | U7 pins 3–6 (XH 6-pin) | same; IO4 = PVDD sense if P2 done |
| IO8 | 12 | **PVDD_SENSE** (ADC1_CH7) | SK9822 data (bodge) |
| IO9 | 17 | **H2-6** | SK9822 clock (bodge) |
| IO10 | 18 | SW2, R51 pull-up | H2-10 (or SW2 if reworked) |
| IO11 | 19 | H2-12 | H2-12 |
| IO12 | 20 | **H2-10** | ESP_TAS_ADR |
| IO13 | 21 | **ESP_TAS_ADR** (H2 13-14) | H2 (spare) |
| IO14 | 22 | **DSP_SELFBOOT** | H2 (spare) |
| IO15–IO18 | 8–11 | H1 pins 1–4 | same |
| IO19 / IO20 | 13 / 14 | USB D− / D+ | same |
| IO21 | 23 | **SCL** | H2 (spare) |
| IO35–IO37 | 28–30 | not connected (Octal PSRAM) | must be freed (rework A1–A5) |
| IO38 | 31 | ENABLE_12V (U15 7-8) | same |
| IO39 | 32 | GOOD_13.2V (U15 5-6) | same |
| IO40 | 33 | ENABLE_3.3V (U15 3-4) | same |
| IO41 | 34 | /FAULT (U14 7-8) | same |
| IO42 | 35 | RESET_AMP (U14 5-6) | same |
| IO43 / IO44 | 37 / 36 | TXD0 / RXD0 (H2-3 / H2-5) | same |
| IO45 | 26 | **H2-11** | SCL |
| IO46 | 16 | **SK9822 data** (R18) | H2-6 |
| IO47 | 24 | **SDA** | DSP_RESET |
| IO48 | 25 | **DSP_RESET** | DSP_SELFBOOT |
| EN | 3 | R52 10 kΩ pull-up, C48, SW1 | bodge 10 kΩ (rework A6) |

Firmware changes for V1.3: `SDA 0→47`, `SCL 45→21`, `DSP_RESET 47→48`,
`DSP_SELFBOOT 48→14`, `ESP_TAS_ADR 12→13`, `LED_CLK 9→3`, `LED_DATA 8→46`, new
`PVDD_SENSE = 8`. The single source of truth is [`tas/main/tas_pins.h`](tas/main/tas_pins.h),
currently still on the V1.2 map.

#### H2 expansion header (V1.3, 2×7)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | +5V | 2 | 3.3V |
| 3 | TXD0 | 4 | GND |
| 5 | RXD0 | 6 | IO9 |
| 7 | GND | 8 | IO0 (BOOT: jumper 7–8 while pressing SW1) |
| 9 | GND | 10 | IO12 |
| 11 | IO45 | 12 | IO11 |
| 13 | TAS_ADR | 14 | ESP_TAS_ADR (jumper 13–14) |

Strapping-pin rules: nothing on H2 may hold **IO0 low** at reset (download mode),
and nothing may pull **IO45 high** at power-up if a module without PSRAM is ever fitted.

#### ESP32-S3 software configuration

These must match the N8R8 module. They are seeded from
[`tas/sdkconfig.defaults`](tas/sdkconfig.defaults).

| Setting | Value | Reason |
|---|---|---|
| Flash size | 8 MB | N8 = 8 MB Quad flash |
| PSRAM | **Octal**, 80 MHz | R8 = 8 MB Octal PSRAM. Quad mode fails. This is why IO35–IO37 are reserved |
| Pin map | [`tas/main/tas_pins.h`](tas/main/tas_pins.h) | The build fails if a pin is set to IO35–IO37 |

<a id="i2s-audio-input"></a>

### I²S audio input

The I²S connector U11 (JST XH, 6-pin) accepts audio from:

- an **SPDIF → I²S receiver module** (e.g. LHY Audio DIR9001, 24-bit / 96 kHz)
- the **DSP board** (ADAU1466 + XU316 USB audio), see the [DSP board README](KiCADv10/DSP_Board/README.md)

| Pin | Signal |
|---|---|
| 1 | GND |
| 2 | +5V (≈ 4.6 V, after D5; powers e.g. the DIR9001 module) |
| 3 | MCLK |
| 4 | LRCK |
| 5 | SCLK (BCLK) |
| 6 | SDIN (DATA) |

CN7 (DSP control) and CN8 (I²S) are both 6-pin JST XH. CN8 pin 2 is +5V and CN7 pin 2 is 3.3V, so a swapped cable puts 5 V on the DSP board's 3.3 V rail. **Label both cables** (CN7/CN8) and the connectors on the silkscreen. The DSP board takes its main power from CN6 and doesn't need CN8 pin 2.

Pinout from the V1.3 KiCad netlist. Earlier versions of this README listed a different
order (1 DATA … 5 +5V, 6 GND); check against your board before plugging in a module.

Series resistors on all four signal lines damp reflections and EMI. The ESP32 does not
drive I²S on the board. On V1.0/V1.1 a test tone can be patched from H2 to U11
([I2S test tone](tas/README.md#i2s-test-tone-h2-to-u11-patch)); the V1.3 H2 no longer
carries those pins.

---

## Production details (JLCPCB)

### PCB fabrication

| Parameter | V1.3 | V1.0/V1.1 (built) |
|---|---|---|
| Layers | 4 | 4 |
| Stack-up | **JLC041621-7628**, 1.6 mm | 1.6 mm |
| Copper (outer / inner) | 2 oz / 1 oz | 2 oz / 1 oz |
| Dimensions | **162.55 × 124.43 mm** | 155.45 × 134.33 mm |
| Base material | FR-4, TG155 | same |
| Colour / silkscreen | Blue / white | same |
| Surface finish | ENIG | same |
| Via covering | Plugged (no via in an SMD pad allowed, see note) | same |
| Min track / spacing | 0.16 / 0.16 mm (2 oz rules) | — |
| Min via | 0.30 mm hole / 0.82 mm pad (default class) | 0.3 / 0.45 mm |
| Electrical test | Flying probe | same |
| Mark on PCB | Remove mark | same |
| Quality | IPC Class 2 | same |

> **Why these choices:** TG155 handles the output-stage heat better than TG135. ENIG
> gives flat pads for the fine-pitch parts (TAS3251 HSSOP-56 at 0.635 mm, LMQ66430
> VQFN-14, TPS7A4701 VQFN-20). 2 oz outer copper carries the PVDD and speaker
> currents. The V1.3 design rules follow JLCPCB's limits for 2 oz outer copper
> ([V1.3-3](hw_review_2026-11-06.md#v13-3)).
>
> **Vias in pads:** "Plugged" fills vias with soldermask, so a via inside an open SMD
> pad (for example U1/U3 pad 15) is not covered and wicks solder during reflow.
> A via in a pad needs **Epoxy Filled & Capped (POFV)**, which costs extra on 4-layer
> boards (free from 6 layers), applies to every via on the board, and is limited to
> about 0.5 mm drill. Decision open in [A33](hw_review_2026-11-06.md#pending).

### SMT assembly

| Parameter | Value |
|---|---|
| PCBA type | Standard |
| Assembly side | **Top side only** |
| Quantity | 5 |
| Edge rails / fiducials | Added by JLCPCB |
| Confirm parts placement | Yes |
| Bake components | Yes |
| Photo confirmation | Yes |
| Board cleaning | Yes |
| Depanel and remove edge rails | Yes |
| Solder paste | High temperature |
| Nitrogen reflow, flying probe, function test, conformal coating | No |
| Packaging | Antistatic bubble film |

> **Recommended for first runs:** *Confirm Parts Placement* and *Photo Confirmation*
> let you verify the orientation of polarised parts before reflow. *Board Cleaning*
> removes flux residue that could cause leakage on the high-impedance analog nodes
> (DAC_AVDD, AGND area).

### Not assembled by JLCPCB

- **L7–L14:** output inductors, one per leg (order from Mouser)
- **Heatsink** and its M3 screws
- **Bottom-side capacitors** (below), order from LCSC
- **DNP options:** R39/R40 (sync), R56 (target mode)
- **Test points:** bare pads, no part

#### Bottom-side parts (hand-soldered)

JLCPCB assembles the **top side only**. Six capacitors sit on the bottom:

- **Four 1206s directly under their U12 pins** for the shortest possible loop.
  U12's DKQ package is top-cooled, so the bottom under it is free.
- **Two 1210 bulk caps** (C20, C68) that moved to the bottom to make room for
  C57–C60 next to the SPK_IN inputs.

| Ref | Function | U12 pin | Part | LCSC | Qty / board |
|---|---|---|---|---|---|
| C108 | PVDD_A bypass (**mandatory**) | 40 | Samsung CL31B105KCHNNNE, 1 µF 100 V X7R 1206 | C13832 | 1 |
| C109 | PVDD_B bypass (**mandatory**) | 35 | Samsung CL31B105KCHNNNE, 1 µF 100 V X7R 1206 | C13832 | 1 |
| C80 | AVDD decoupling | 23 | Samsung CL31B105KCHNNNE, 1 µF 100 V X7R 1206 | C13832 | 1 |
| C81 | C_START (pop-free ramp) | 24 | Yageo CC1206JRX7R9BB223, 22 nF 50 V X7R 1206 | C527321 | 1 |
| C20 | 12V_GVDD bulk | — | Samsung CL32B106KBJNNNE, 10 µF 50 V X7R 1210 | C138687 | 1 |
| C68 | 3.3 V (DAC_DVDD) bulk | — | Samsung CL32B106KBJNNNE, 10 µF 50 V X7R 1210 | C138687 | 1 |

Per 5 boards: **15 × C13832**, **5 × C527321** and **10 × C138687** (order a few spares).

- **C108/C109 are mandatory.** Without them, output ringing at high PVDD can exceed
  the pin ratings and damage the TAS3251. The In2 PVDD plane doesn't replace them.
- **C_START = 22 nF** gives a slower start-up ramp. TI recommends 10 nF for best
  pop/click; the value will be decided after the pop test ([A15](hw_review_2026-11-06.md#pending)).
- R38/R56 (FREQ_ADJ) are planned to move to the bottom as well
  ([A4](hw_review_2026-11-06.md#pending)). R38 then joins this list.

**Ordering checklist:**

1. JLCPCB doesn't ship loose parts with a PCBA order. Buy the bottom parts from **LCSC**
   as a separate order.
2. The bottom footprints (and DNP R56) are set to **Exclude from position files**, so the
   CPL contains top-side parts only.
3. They stay in the KiCad BOM. On JLCPCB's BOM page set
   **C20, C68, C80, C81, C108, C109 → Do Not Place**, so they are neither quoted nor
   assembled and no double-sided assembly is charged.
4. Solder them after the boards arrive, **before the first power-up**.

---

## Design files and tools

### KiCad 10 (V1.3)

The V1.3 design lives in [`KiCADv10/`](KiCADv10/) (branch `hw/pcb-layout`):
schematic (5 sheets), PCB, custom rules (`NeatAmp.kicad_dru`) and libraries.

- `libs/easyeda2kicad.*`: LCSC parts fetched with `get_lcsc_libs.sh`.
- `NeatAmp_custom`: hand-made footprints (output inductors, TAS3251 + heatsink).
- ⚠️ The USB-C footprint (C165948) is hand-edited. **Don't re-run `get_lcsc_libs.sh`
  for C165948**: `--overwrite` would undo the fixes.
- A V1.3 schematic PDF will be exported once the layout is finished.

Details: [KiCADv10/README.md](KiCADv10/README.md).

### EasyEDA Pro (V1.0–V1.2)

The earlier revisions are in [`EasyEDA-Pro/`](EasyEDA-Pro/) (made with EasyEDA Pro
V3.2.149, V1.2 with V3.2.209). To use the custom component library, link it into
your EasyEDA Pro libraries directory and restart EasyEDA Pro:

```bash
# macOS / Linux
cd ~/Documents/EasyEDA-Pro/libraries
ln -s /path/to/NeatAmpTAS3251/EasyEDA-Pro/libraries/* .
```

```cmd
:: Windows (Command Prompt as Administrator)
cd %USERPROFILE%\EasyEDA-Pro\libraries
mklink /D NeatAmpTAS3251-lib C:\path\to\NeatAmpTAS3251\EasyEDA-Pro\libraries
```

The library appears under `NeatAmpTAS3251-lib` in the **Libraries** panel.

---

## Revision history

### V1.3 (KiCad 10, in progress)
See [What's new in V1.3](#whats-new-in-v13) and the
[hardware review](hw_review_2026-11-06.md).

### V1.2 (EasyEDA Pro, not produced)

- **ESP32-S3 module pins 28/29/30 (IO35/IO36/IO37) no longer used.** On the N8R8 these
  belong to the internal Octal PSRAM. V1.0/V1.1 used them for SW2/C51 and the status LEDs,
  which corrupts PSRAM and crashes the firmware. LEDs moved to IO8/IO9, SW2 to IO10
  with a new R51 pull-up.
- PCB re-routed, DRC clean. Outline, connectors and heatsink area unchanged.

### V1.1

- ESP32 USB-C connector was rotated 180° on V1.0. Fixed.
- JLCPCB production settings documented.

### V1.0

- First prototype, routed in EasyEDA Pro. 5 boards built by JLCPCB.

### Known issues from the original design

- Silkscreen polarity of C25–C28 was inverted. Resolved by using non-polarised X7R ceramics.
- Heatsink footprint needed rework. Resolved in V1.3 with the ATS heatsink.

---

## Next versions: ideas

- Ideal-diode OR instead of D3/D5: removes ~0.7 W of diode loss at full digital load and gives a true 5.0 V (then the SK9822 lines need a 5 V buffer) ([P2-3](hw_review_2026-11-06.md#p2-3), [P2-10](hw_review_2026-11-06.md#p2-10)).
- A real BOOT button on IO0 instead of the H2 jumper ([P2-4](hw_review_2026-11-06.md#p2-4)).
- Wire the PSU's DC-OK contact to a GPIO as an early mains-off warning.
- Enclosure: the supplied 3D shell has **not passed JLCPCB's manufacturing review** and
  needs a redesign before production. It is included for reference only.

---

## Original project and license

- Based on [jmf13/NeatAmpTAS3251](https://github.com/jmf13/NeatAmpTAS3251/tree/master).
  This project extends it with the ESP32-S3 controller, a redesigned power supply,
  DSP preparation and the inductor comparison.
- License: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), inherited from the original.
