# NeatAmp V1.0 – V1.2 (older versions)

<p align="center">
  <img src="Pictures/V1.2_PCB_3D.png" width="800">
</p>
<p align="center"><em>V1.2 PCB (EasyEDA Pro). V1.0/V1.1 look the same apart from the routing.</em></p>

Everything about the EasyEDA Pro revisions lives here. The current design, **V1.3 (KiCad 10)**, is
described in the main [README.md](README.md).

The five V1.0/V1.1 prototypes (built by JLCPCB) are used for firmware development and the first
bench and listening tests. V1.2 was laid out but never produced.

## What to do with a V1.0/V1.1 board

1. **Before every connection:** check CN1 polarity with a meter. Q1 is mounted the wrong way round,
   so a reversed supply is **not** blocked. → [workaround](#not-possible-on-v10v11-work-around-instead)
2. **Before the first power-up:** changes [1–4](#must-do-before-the-first-power-up) (free IO35–IO37,
   EN pull-up, remove C1, fit shunts). Soldering steps:
   [rework checklist A–B](tas/README.md#hardware-v10v11-rework-checklist-before-first-power-up).
3. **Before full PVDD / high power:** change [5](#must-do-before-running-at-full-pvdd-and-high-power)
   (1 µF PVDD bypass, rework A8). Until then stay at **20–24 V PVDD**, low volume.
4. **To get V1.3 behaviour** (pop-free on/off, slow-blow fuse, SW2): changes
   [6–9](#recommended-makes-the-board-behave-like-v13).
5. **Optional audio swaps:** changes [10–12](#optional-audio-refinements-same-footprints).
6. **Then run the tests** in [section 2](#2-tests-on-v10v11-before-v13-is-finalised): their results
   decide open V1.3 values (C_START, inductors, film caps, R38).
7. **Firmware:** V1.0/V1.1 keep the V1.2 pin map ([pin map](#esp32-s3-pin-map-v10v11-vs-v13)).

Full reasoning per finding: [hw_review_2026-11-06.md](hw_review_2026-11-06.md).

> Names in this document follow the **V1.0/V1.1 silkscreen** (U7, U10, U11, U13, U14, U15, H2,
> TP9 …). The V1.3 names are in the [connector rename table](#connector-names-v10v12--v13)
> (e.g. U14 → CN9, U15 → CN10, H2 → CN12).

## Contents

- [Version overview](#version-overview)
- [1. Changes (upgrading V1.0/V1.1 towards V1.3)](#1-changes-upgrading-v10v11-towards-v13)
- [2. Tests on V1.0/V1.1 before V1.3 is finalised](#2-tests-on-v10v11-before-v13-is-finalised)
- [3. Hardware differences from V1.3](#3-hardware-differences-from-v13)
- [4. Design files: EasyEDA Pro](#4-design-files-easyeda-pro)
- [5. Revision history V1.0–V1.2](#5-revision-history-v10v12)

---

## Version overview

| Version | Tool | State |
|---|---|---|
| V1.0 | EasyEDA Pro | 5 boards built (JLCPCB). Needs the rework below before use |
| V1.1 | EasyEDA Pro | USB-C orientation fix. Same rework as V1.0 otherwise |
| V1.2 | EasyEDA Pro | Layout done, DRC clean, **not produced**. Superseded by V1.3 |

What changed from V1.2 to V1.3 (with links to each review finding):
[What's new in V1.3](README.md#whats-new-in-v13).

---

## 1. Changes (upgrading V1.0/V1.1 towards V1.3)

Most V1.3 fixes can be retrofitted by hand. The tables summarise what to do and how
important it is. The *Steps* column links to the detailed instructions with checks after each step.

### Must do before the first power-up

| # | V1.3 change | What to do on V1.0/V1.1 | Steps |
|---|---|---|---|
| 1 | IO35–IO37 are reserved for the Octal PSRAM (fixed in V1.2) | Remove C51, R17, R18. Bodge the status LEDs to IO8/IO9. Don't press SW2 (or move it to IO10) | [A1–A5](tas/README.md#a-rework-soldering-iron-board-unpowered) |
| 2 | EN pull-up R52 | 10 kΩ from TP9 (EN) to 3.3 V | [A6](tas/README.md#a-rework-soldering-iron-board-unpowered) |
| 3 | C1 DNP on the 13.2 V buck | Remove C1 (10 nF). TP2 must then read 13.2 V | [A7](tas/README.md#a-rework-soldering-iron-board-unpowered) |
| 4 | Shunts on U14/U15/H2/U13 | Fit all control shunts. U13: **exactly one** pair, 3-4 = 10 kΩ = 600 kHz | [B](tas/README.md#b-shunts--jumpers) |

### Must do before running at full PVDD and high power

| # | V1.3 change | What to do on V1.0/V1.1 | Steps |
|---|---|---|---|
| 5 | 1 µF PVDD bypass at pins 35/40 (C108/C109) | Solder a 1 µF 100 V X7R from the PVDD copper nearest each pin to GND, shortest loop. **Never on the pin row** | [A8](tas/README.md#a-rework-soldering-iron-board-unpowered), [review](hw_review_2026-11-06.md#v10-pvdd) |

Until then, run at reduced PVDD (20–24 V) and low volume only.

### Recommended (makes the board behave like V1.3)

| # | V1.3 change | What to do on V1.0/V1.1 | Steps |
|---|---|---|---|
| 6 | RESET_AMP / ENABLE_12V default off | 4.7 kΩ U15-8 → GND; remove R45 and add 10 kΩ U14-6 → GND | [P1](tas/README.md#optional-pop-free-rework-v13-equivalent) |
| 7 | PVDD sense | 100 kΩ / 6.8 kΩ / 100 nF divider from TP1 to U7 pin 3 (**IO4** instead of IO8) | [P2](tas/README.md#optional-pop-free-rework-v13-equivalent) |
| 8 | F1 slow-blow | Replace F1 with 0452005.MRL (same footprint) | [P3](tas/README.md#optional-pop-free-rework-v13-equivalent) |
| 9 | SW2 user button on IO10 | Cut the trace to IO35, wire SW2 to IO10, add a 10 kΩ pull-up | [SW2 on IO10](tas/README.md#optional-sw2-on-io10-v12-equivalent) |

Without 6–8 the board works, but clicks at switch-on and thumps at switch-off.
Mute before switching off the mains ([P4](tas/README.md#optional-pop-free-rework-v13-equivalent)),
and power up from a current-limited supply rather than hot-plugging a stiff 36 V one.

### Optional (audio refinements, same footprints)

These are not in the firmware README's checklist yet. They are simple part swaps on
existing pads:

| # | V1.3 change | What to do on V1.0/V1.1 |
|---|---|---|
| 10 | 1 µF at DAC_DVDD / DAC_AVDD pins (C67/C61) | Replace the 100 nF caps at U12 pins 9 and 56 with 1 µF X7R ≥ 25 V of the same size |
| 11 | Thin-film DAC network | Replace R23–R26 (499 Ω) and R27–R30 (100 kΩ) with 0.1 % thin-film parts of the same size |
| 12 | R55 10 kΩ in series with U2 EN | Low priority. Only matters if 3.3 V is present without 13.2 V (USB-C powering) |

### Not possible on V1.0/V1.1: work around instead

| V1.3 change | Workaround on V1.0/V1.1 |
|---|---|
| Q1 reverse-polarity FET orientation | **Check CN1 polarity with a meter before every connection** ([step 12a](tas/README.md#d-first-36-v-power-up)) |
| USB-C (V1.0 only, rotated) | Flash over UART ([section C](tas/README.md#c-flash-the-firmware-first-without-36-v)). No JTAG debugging on V1.0 |
| I²C off IO0/IO45 | Stays on IO0/IO45. Harmless on the N8R8 module. If a warm reset leaves the board in download mode, power-cycle it |
| Pin map (LEDs, DSP pins, ADR) | V1.0/V1.1 boards keep the V1.2 firmware pin map. V1.3 needs the new map ([open item A17](hw_review_2026-11-06.md#pending)) |
| Grounded heatsink, wider board, 2 oz design rules, AGND rework, L15 ferrite, R38 next to FREQ_ADJ | Layout changes, not retrofittable |
| Separate DSP board power (main CN6) | No CN6 on V1.0/V1.1. A future DSP board can only take 3.3 V/+5V from U10/U11, which overloads U4 with a heavy DSP program ([P2-10](hw_review_2026-11-06.md#p2-10)). Test the DSP board on a V1.3 main board, or feed it from a bench supply |

The remaining differences between a reworked board and V1.2/V1.3 are listed in
[Reworked V1.0/V1.1 vs V1.2](tas/README.md#reworked-v10v11-vs-v12).

---

## 2. Tests on V1.0/V1.1 before V1.3 is finalised

V1.0 and V1.3 share the schematic core (TAS3251, bucks, LDOs, output filter, ESP32-S3), so
most bench questions can be answered on a reworked V1.0 **before** the V1.3 Gerbers go out.
Each test below is the V1.0 version of a test in the review's
[HW tests list](hw_review_2026-11-06.md#hw-tests) (T-numbers). The last column says which
V1.3 decision it feeds. Where a fix would need a new layout, it goes to **2.0** instead.

Do at least changes 1–5 above first. Run 3–4 and 6 on a current-limited bench supply at 20–24 V.

### A. Before ordering V1.3 (results change the V1.3 design)

| # | Test on V1.0/V1.1 | Ref | Pass criterion | Decides in V1.3 |
|---|---|---|---|---|
| 1 | **I²C scan** of the TAS3251 with ADR low and high | T13 | Address found (firmware expects 0x48/0x49, datasheet check noted 0x4A) | Firmware address constant; no hardware change expected |
| 2 | **Buck switching:** scope SW of U1 and U3 at idle and under load | T5 | Continuous ~2.2 MHz (U3 ~1.8–2.0 MHz), spread spectrum, no bursts | Keep FPWM / MODE pin as is |
| 3 | **U1 load step** with C1 removed | T5, [P0-5](hw_review_2026-11-06.md#p0-5) | 13.2 V settles cleanly, no ringing at TP2 | Keep C1 DNP, or fit 47 pF C0G |
| 4 | **3.3 V rail (U4) under ESP32 Wi-Fi TX:** ripple, load-step dip, PFM bursts at light load | T14, [U4 check](hw_review_2026-11-06.md#p2-10-u4) | Aim: dip < 100 mV (3 %), no audible PFM noise on DAC_DVDD | Confirms the A28 cap additions; if PFM is audible, add AP63201 pads (V1.3) or swap the part (2.0) |
| 5 | **Temperatures** of U3, D5, U4 at full digital load | T14 | U3 and D5 well below their limits inside a closed box | If D5 is hot: ideal-diode OR → **2.0** ([P2-3](hw_review_2026-11-06.md#p2-3)) |
| 6 | **Pop/click** at mains on/off, idle and loud, quick off → on (needs changes 6–8 and the switch-off firmware) | T8, [P0-7](hw_review_2026-11-06.md#p0-7) | No audible pop or thump | **C_START (C81): 22 nF or 10 nF** (A15); switch-off thresholds for the firmware (A18/A19) |
| 7 | **THD+N 20 Hz–1 kHz** and hum/noise at idle | T10, [P2-2](hw_review_2026-11-06.md#p2-2) | No rise at low frequencies from C57–C60, no hum | Coupling caps stay X7R (else bipolar electrolytic). If hum: **merge AGND into GND** in the V1.3 layout ([V1.3-4 #4](hw_review_2026-11-06.md#v13-4-f4)) |
| 8 | **Output inductor comparison:** MA5172-AE vs XGL1712-103 (both 10 µH), optionally MA5173-AE 7 µH | T12, [P1-1](hw_review_2026-11-06.md#p1-1) | Distortion, response, buzz, idle temperature | Delete the unused inductor footprints in V1.3 (A9) or keep both |
| 9 | **Frequency response** into 4 Ω / 8 Ω / open, against the calculated table | T11, [P2-6](hw_review_2026-11-06.md#p2-6) | Aim: within ~0.5 dB of the calculation | Film-cap values (A13) |
| 10 | **PWM frequency** 600 / 500 / 450 kHz (U13 pairs 3-4 / 5-6 / 7-8) | [V1.3-4 #6](hw_review_2026-11-06.md#v13-4-f6) | Lowest idle current and distortion without AM-band issues | R38 value (default 10 kΩ = 600 kHz) |

### B. At full PVDD (needs change 5, or a V1.3 board)

| # | Test on V1.0/V1.1 | Ref | Pass criterion | Decides |
|---|---|---|---|---|
| 11 | **Inrush** at mains switch-on with the real PSU: current probe on the supply input | T6, [P0-4](hw_review_2026-11-06.md#p0-4) | I²t ≪ 12 A²s (F1 derated) | F1 rating; NTC or soft-start → 2.0 if needed |
| 12 | **UHP-500-36 start-up** into ~6600 µF | T7 | No hiccup | PSU choice / bulk capacitance |
| 13 | **SPK_OUT overshoot** at the pins at 35 V and high power | T9, [V1.0 PVDD](hw_review_2026-11-06.md#v10-pvdd) | Peaks well below 50 V | Confirms C108/C109 placement under the pins in V1.3 |

### C. Firmware to finish on V1.0/V1.1

These don't need V1.3 hardware and are easiest to develop on a reworked V1.0:

- [ ] Switch-on sequence: wait for PVDD ≥ 33 V and GOOD_13.2V, I²S running before RESET_AMP is released, unmute by volume ramp (A18).
- [ ] Switch-off path: poll PVDD ≤ 1 ms, below ~30 V soft-mute → DAC_MUTE → RESET_AMP → ENABLE_12V low, latched; also on /FAULT and before reset/OTA (A19). On V1.0 PVDD sense is on **IO4** (change 7).
- [ ] Over-temperature recovery in `SystemController::handleFault()`.
- [ ] Prepare the V1.3 pin map in `tas/main/tas_pins.h` behind a build option, so the same firmware runs on both (A17).

Record results (scope shots, numbers) in the review under the matching T-number, and tick the
item in its [open items summary](hw_review_2026-11-06.md#open-items).

---

## 3. Hardware differences from V1.3

Details of V1.0–V1.2 hardware that the main README no longer describes.

### Connector names (V1.0–V1.2 → V1.3)

All connectors were renamed to CN in V1.3. V1.0–V1.2 silkscreen still shows the old names.

| V1.0–V1.2 | V1.3 | Function |
|---|---|---|
| U7 | CN4 | Expansion, JST XH 6-pin |
| U10 | CN7 | DSP control (I²C, reset, selfboot), JST XH 6-pin |
| U11 | CN8 | I²S to/from DSP board, JST XH 6-pin |
| U13 | — (R38) | PWM frequency header, replaced by one resistor |
| U14 | CN9 | ESP32 ↔ TAS3251 control jumpers, 2×4 |
| U15 | CN10 | Power-control jumpers, 2×4 |
| H1 | CN11 | 4-pin header |
| H2 | CN12 | Expansion header (2×12 → 2×7) |
| H3 | CN13 | Oscillator sync (OSC_IOM/IOP) + SDOUT, 4-pin |
| USBC1 | CN14 | USB-C |
| — | CN6 | New in V1.3: DSP board power, JST XH 4-pin |

### Parts that differ

- **C1** (feed-forward cap on the 13.2 V buck U1): 10 nF on V1.0–V1.2, ~50× over TI's limit.
  Remove it (change 3). V1.3: DNP. → [P0-5](hw_review_2026-11-06.md#p0-5)
- **D3, D5, LED1, LED2 polarity:** pad 1 was on the wrong net for the LCSC parts. Check them with a
  meter, [rework step A9](tas/README.md#a-rework-soldering-iron-board-unpowered).
  → [A31](hw_review_2026-11-06.md#open-items)
- **C25–C28:** silkscreen polarity was inverted on the original design. Resolved by using
  non-polarised X7R ceramics.
- **CLIP LED** had the same colour as FAULT (yellow in V1.3).

### PWM frequency header U13

V1.0/V1.1 set FREQ_ADJ with header U13 instead of R38: fit **exactly one** pair,
3-4 / 5-6 / 7-8 = 10 / 20 / 30 kΩ = **600 / 500 / 450 kHz**; pair 1-2 = 3.3 V.
Earlier versions of the README listed 768 / 576 / 384 kHz; the datasheet gives 600 / 500 / 450 kHz.

### Test points removed in V1.3

These exist on V1.0–V1.2 boards only. On V1.3, probe here instead:

| Old TP | Net | Probe instead (V1.3) |
|---|---|---|
| TP9 | ESP32 EN | SW1 pin 2 pad |
| TP10 / TP11 | TXD / RXD | CN12 pin 3 / pin 5 |
| TP12 | IO10 (SW2) | SW2 pin 1 pad |
| TP18 | 12V_GVDD | TP3 |
| TP19 | TAS_MUTE | CN9 pin 2 |
| TP20 / TP22 / TP24 / TP26 | OUTA+ / OUTA− / OUTB+ / OUTB− | output inductor THT pads |
| TP25 | U12 AVDD | C80 pad on the bottom side |
| TP27 | 5 V buck output (before D5) | C31–C35 pads |
| TP28 / TP29 | TAS_FAULT / TAS_RESET | CN9 pin 8 / pin 6 |
| TP30 | PVDDLMQ | C2–C7 pads |

### ESP32-S3 pin map (V1.0/V1.1 vs V1.3)

V1.0/V1.1 boards (after rework) use the V1.2 firmware pin map. SK9822 LEDs are on IO8/IO9
(bodge, data/clock) on V1.2 and reworked V1.0/V1.1.

| GPIO | Module pin | V1.0/V1.1 (after rework) | V1.3 |
|---|---|---|---|
| IO0 | 27 | SDA | CN12-8 (BOOT jumper) |
| IO3 | 15 | H2-4 | SK9822 clock |
| IO4 | 4 | U7 pin 3; PVDD sense if change 7 done | CN4 pin 3 |
| IO8 | 12 | SK9822 data (bodge) | PVDD_SENSE |
| IO9 | 17 | SK9822 clock (bodge) | CN12-6 |
| IO10 | 18 | H2-10 (or SW2 if reworked) | SW2, R51 pull-up |
| IO12 | 20 | ESP_TAS_ADR | CN12-10 |
| IO13 | 21 | H2 (spare) | ESP_TAS_ADR |
| IO14 | 22 | H2 (spare) | DSP_SELFBOOT |
| IO21 | 23 | H2 (spare) | SCL |
| IO35–IO37 | 28–30 | must be freed (rework A1–A5) | not connected (Octal PSRAM) |
| IO45 | 26 | SCL | CN12-11 |
| IO46 | 16 | H2-6 | SK9822 data |
| IO47 | 24 | DSP_RESET | SDA |
| IO48 | 25 | DSP_SELFBOOT | DSP_RESET |
| EN | 3 | bodge 10 kΩ (rework A6) | R52 10 kΩ pull-up |

All other pins are the same as in the main README's [pin map](README.md#esp32-s3-pin-map).
I²C on IO0/IO45 is harmless on the N8R8 module; if a warm reset leaves the board in download
mode, power-cycle it.

### I²S test tone

On V1.0/V1.1 a test tone can be patched from H2 to U11
([I2S test tone](tas/README.md#i2s-test-tone-h2-to-u11-patch)). The V1.3 H2/CN12 no longer carries
those pins.

### PCB fabrication (as built)

| Parameter | V1.0/V1.1 | V1.3 |
|---|---|---|
| Layers / thickness | 4, 1.6 mm | 4, 1.6 mm (JLC041621-7628) |
| Copper (outer / inner) | 2 oz / 1 oz | 2 oz / 1 oz |
| Dimensions | 155.45 × 134.33 mm | 162.55 × 124.43 mm |
| Min via | 0.3 / 0.45 mm | 0.30 / 0.82 mm |
| Other settings | TG155, ENIG, blue/white, plugged vias, flying probe | same |

Heatsink: V1.0–V1.2 had a footprint that needed rework; V1.3 uses the ATS heatsink
([V1.3-1](hw_review_2026-11-06.md#v13-1)).

---

## 4. Design files: EasyEDA Pro

The V1.0–V1.2 revisions are in [`EasyEDA-Pro/`](EasyEDA-Pro/) (made with EasyEDA Pro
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

<p align="center">
  <img src="Pictures/V1.2_PCB_TOP.png" width="800">
</p>
<p align="center"><em>V1.2 PCB, top view</em></p>

---

## 5. Revision history V1.0–V1.2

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
