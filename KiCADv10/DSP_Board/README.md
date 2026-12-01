# NeatAmp DSP board — ADAU1466 + XU316 (USB audio)

A small 4-layer board stacked on the NeatAmp V1.3 main board. It carries:

- **ADAU1466** (Analog Devices SigmaDSP): EQ, crossover, volume, ASRC, S/PDIF receiver.
- **XU316-1024-QF60B** (XMOS xcore.ai): USB Audio Class 2.0 sound card over USB-C, outputs I²S to the ADAU1466.
- An **optical S/PDIF input** (PLR237/T10BK) into the ADAU1466.

The ADAU1466 then sends I²S to the TAS3251 on the main board through CN3 → main CN8.

> Status (2026-11-30): **schematic in progress.** Connectors, regulators, ADAU1466, XU316,
> USB-C, optical input, and the XU316 **QSPI flash, 24 MHz crystal and JTAG header** are
> placed, as are the XU316 **1.8 V LDO** and **reset supervisor**. Most other power and signal
> wiring is still to do (see [Open items](#open-items)).

Main project overview: [../../README.md](../../README.md). Design reasoning, open items and
bench tests for this board: **[DSP board hardware review](../../hw_review_DSP_board.md)** (items D1–D7).
The main-board side (CN6 power connector, 3.3 V budget) is in the main review,
[P2-10](../../hw_review_2026-11-06.md#p2-10).

---

## Contents

- [Signal flow](#signal-flow)
- [Board](#board)
- [Connectors](#connectors)
- [Power](#power)
  - [XU316 1.8 V rail and reset](#xu316-18-v-rail-and-reset)
- [XU316 overview](#xu316-overview)
- [XU316 boot flash, crystal and JTAG](#xu316-boot-flash-crystal-and-jtag)
- [Programming the XU316](#programming-the-xu316)
- [USB audio to I2S firmware](#usb-audio-to-i2s-firmware)
- [Clocking between XU316 and ADAU1466](#clocking-between-xu316-and-adau1466)
- [Open items](#open-items)

---

## Signal flow

```text
PC / phone ── USB-C (CN4) ──→ XU316 (USB Audio 2.0) ── I²S/TDM ──┐
                                                                 ├─→ ADAU1466 DSP ── I²S ── CN3 ──→ main CN8 ──→ TAS3251
Optical S/PDIF (U6 PLR237) ───────────── SPDIF_IN ───────────────┘
ESP32-S3 (main board) ── I²C, DSP_RESET, DSP_SELFBOOT ── CN2 ──→ ADAU1466 (and later XU316 control)
```

## Board

| | |
|---|---|
| Project | `NeatAmp_DSP.kicad_pro` (KiCad 10), four top-level sheets feeding one PCB: `NeatAmp_DSP.kicad_sch` (overview), `DSP_ADAU1466.kicad_sch`, `Power_DC.kicad_sch`, `USB_Audio_XU316.kicad_sch`. Rails (3.3V, +1V8, +1V2, +0V9, GND) are global power symbols; DSP_RESET is a global label |
| Stack-up | 4 layers, 1.6 mm, **1 oz** outer copper, JLC rules 0.1 mm min track/space |
| Outline | L-shape, 71.3 × 71.0 mm (≥ 70 × 70 mm for JLC Standard PCBA), top-left corner R 4.572 mm |
| Mounting | 4 × M3 standoffs (15–20 mm) at main-board MH2/MH5/MH6/MH7. Same XY coordinates as `NeatAmp.kicad_pcb` |
| Assembly | Top side only. The bottom faces the main board, so no parts there |

The DSP outline is drawn on the main board's Dwgs.User layer for placement checks.

## Connectors

All JST XH, wired with straight cables (pin 1 → pin 1).

| DSP | Main board | Pins |
|---|---|---|
| CN1, XH 4-pin | CN6 | 1–2 +5V_IN (main 5V_PVDD, ≈ 5.0 V, up to ~0.8 A), 3–4 GND |
| CN2, XH 6-pin | CN7 | 1 GND, 2 main 3.3V (**not used here**), 3 DSP_RESET, 4 SDA, 5 SCL, 6 DSP_SELFBOOT |
| CN3, XH 6-pin | CN8 | 1 GND, 2 main +5V (**not connected here**), 3 MCLK, 4 LRCK, 5 SCLK, 6 SDIN (DSP → TAS3251) |
| CN4, USB-C | — | XU316 USB (TYPE-C-31-M-12, C165948, same part and hand-edited footprint as main CN14) |
| CN5, 2×5 1.27 mm | — | XU316 JTAG (xSYS2) for the XTAG4 debugger |

⚠️ CN2 and CN3 are both 6-pin XH. On the main board CN8 pin 2 is +5V, so a swapped cable
would put 5 V where 3.3 V is expected. That is why CN2 pin 2 and CN3 pin 2 are left
unconnected on this board (review A26). Label the cables anyway.

**Back-powering:** while the main board's PVDD is off, this board is unpowered (CN1 comes
from 5V_PVDD). The ESP32 firmware must then keep I²S, DSP_RESET and DSP_SELFBOOT low or
high-Z, or it feeds the chips through their I/O protection diodes.

## Power

All rails are made on this board from +5V_IN ([D2](../../hw_review_DSP_board.md#d2), [power architecture](../../hw_review_DSP_board.md#power-architecture)).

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
- **Input:** 47–100 µF bulk + ceramics at CN1. The bucks' 4 ms soft-start limits inrush.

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
- **To do:** the U3 (0.9 V) output isn't wired yet. Give it the net label `+0V9` when the bucks are wired.

---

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
| CN5 | HX PZ1.27-2x5P TP, 2×5 1.27 mm SMD vertical header | C41376037 | xSYS2 JTAG-only header for the XTAG4 |
| C5 | 100 nF 0402 | C307331 | CN5 VREF (+1V8) decoupling |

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

### JTAG header CN5 (xSYS2, datasheet appendix G.3)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | VREF = +1V8 (VDDIOB18) | 2 | TMS |
| 3 | GND | 4 | TCK |
| 5 | GND | 6 | TDO |
| 7 | GND | 8 | TDI |
| 9 | GND | 10 | RST_N |

- Same layout as the ARM Cortex 10-pin debug header. The header isn't keyed, so mark pin 1
  clearly on the silkscreen.
- JTAG runs at **1.8 V**. XMOS says to use only 1.8 V adapters: **XTAG4 or newer**.
- No xSCOPE link is wired (the full 2×10 xSYS2 header would add it). Debug printing then goes
  over JTAG, which is slower but fine for this project.

## Programming the XU316

1. Install the free **XMOS XTC Tools**: `xcc` (compiler), `xrun` (load into RAM and run/debug),
   `xflash` (write the boot flash).
2. Connect an **XTAG4** to CN5 and power the board.
3. Development: `xrun --io app.xe` loads the firmware into SRAM without touching the flash.
4. Write the flash: `xflash app.xe`. The board then boots from U7 on every power-up.
5. **Field updates over USB-C (DFU):** the XMOS USB Audio firmware supports USB DFU. After the
   first JTAG flash, new firmware can be loaded over USB-C without the XTAG.
   `xflash --factory app.xe` writes a factory image that DFU upgrades can't overwrite, so a bad
   upgrade can always fall back to it.

## USB audio to I2S firmware

XMOS provides the reference application **`sw_usb_audio`** built on **`lib_xua`**. It already does
what this board needs: a USB Audio Class 2.0 device that sends I²S/TDM to a codec or DSP.

- **UAC2** works without drivers on macOS, Linux, Android and Windows 10 (1703) or later.
  UAC1 is optional.
- Up to 192 kHz, 24/32-bit, asynchronous mode: the host follows the board's audio clock.
- I²S or TDM, XU316 as clock master or slave.

How it's defined (names as in `lib_xua`; check them against the current XMOS docs):

1. **Board file (`.xn`):** chip type, crystal (24 MHz), flash, and the port names used, e.g.
   `PORT_I2S_DAC0`, `PORT_I2S_BCLK`, `PORT_I2S_LRCLK`, `PORT_MCLK_IN` mapped to the pins chosen
   for the ADAU1466 link.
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
  USB audio, the optical S/PDIF input and the DSP's I²S output to the TAS3251 then never need
  to share one clock.
- The alternative is fully synchronous: the XU316 MCLK also feeds ADAU1466 MCLKI. That avoids
  sample-rate conversion on the USB path, but the S/PDIF input still needs an ASRC, and
  switching between sources gets harder.

---

## Open items

Tracked in the **[DSP board hardware review](../../hw_review_DSP_board.md#open-items)**:

| Item | What | State |
|---|---|---|
| [D1](../../hw_review_DSP_board.md#d1) | Board skeleton, outline, standoffs, parts | Open: standoff height, access to parts underneath |
| [D2](../../hw_review_DSP_board.md#d2) | Regulators 3.3 / 1.2 / 0.9 V, EN sequencing | Parts placed, wiring open; label U3 output `+0V9` |
| [D3](../../hw_review_DSP_board.md#d3) | XU316 flash, crystal, JTAG | Done (schematic) |
| [D4](../../hw_review_DSP_board.md#d4) | XU316 1.8 V LDO and reset supervisor | Done (schematic) |
| [D5](../../hw_review_DSP_board.md#d5) | XU316 power pins, USB-C, I²S/I²C pins, ADAU1466 wiring, ERC | Open |
| [D6](../../hw_review_DSP_board.md#d6) | Layout rules | Open |
| [D7](../../hw_review_DSP_board.md#d7) | Bench tests for the first board | Open |
