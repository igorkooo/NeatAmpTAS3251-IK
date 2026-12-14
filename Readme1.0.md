# NeatAmp V1.0 / V1.1 boards — rework and tests

The five V1.0/V1.1 prototypes (EasyEDA Pro, built by JLCPCB) are used for firmware
development and the first bench and listening tests. This document covers:

1. [What to change on them](#1-changes-upgrading-v10v11-towards-v13) to bring them as close to V1.3 as possible.
2. [What to test on them](#2-tests-on-v10v11-before-v13-is-finalised) before V1.3 is ordered, and which
   result decides what in V1.3 (or pushes it to 2.0).

Main project README (V1.3): [README.md](README.md).
Step-by-step soldering instructions: the
[V1.0/V1.1 rework checklist](tas/README.md#hardware-v10v11-rework-checklist-before-first-power-up)
in the firmware README. Full reasoning per finding: [hw_review_2026-11-06.md](hw_review_2026-11-06.md).

> Names in this document follow the **V1.0/V1.1 silkscreen** (U7, U10, U11, U13, U14, U15, H2,
> TP9 …). The V1.3 names are in the README's
> [rename table](README.md#whats-new-in-v13) (e.g. U14 → CN9, U15 → CN10, H2 → CN12).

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
| 13 | **SPK_OUT overshoot** at the pins on **all four outputs** (A+, A−, B+, B−), at 35 V, 4 Ω, idle and high power. Probe at the pin/lane next to U12 with a ground spring to the nearest GND via (no long ground clip), scope ≥ 200 MHz. Record peak, undershoot, ringing frequency and decay, rising and falling edge | T9, [V1.0 PVDD](hw_review_2026-11-06.md#v10-pvdd) | Peaks well below 50 V (abs. max SPK_OUT; ~15 V headroom at 35 V), undershoot not far below −0.3 V | Confirms C108/C109 and C85/C74 placement in V1.3. Repeat on the first V1.3 board |
| 14 | **A+ vs A− (B+ vs B−) edge comparison** from the shots of test 13: rise/fall time, overshoot, ringing | T9 | On V1.3 the halves of a channel look alike (C73/C83 now on B.Cu behind pins 43/32, BST loop ~6 mm like C72/C82) | On V1.0: whether a long BST loop shows at all. On V1.3: confirms the C73/C83 move |
| 15 | **Bootstrap stress:** 20 Hz sine into 4 Ω, up to and into clipping, both channels, at 35 V | T9 | No BST UVP or other fault (/FAULT pin, fault register), no half-bridge dropouts on the scope | 33 nF BST value and the BST loop layout |
| 16 | *Optional:* **near-field probe** sweep over U12, output lanes and inductors at idle and high power, V1.0 vs V1.3 | — | V1.3 not worse than V1.0; no strong peaks in the AM band | EMC pre-check before a box build |

### C. Firmware to finish on V1.0/V1.1

These don't need V1.3 hardware and are easiest to develop on a reworked V1.0:

- [ ] Switch-on sequence: wait for PVDD ≥ 33 V and GOOD_13.2V, I²S running before RESET_AMP is released, unmute by volume ramp (A18).
- [ ] Switch-off path: poll PVDD ≤ 1 ms, below ~30 V soft-mute → DAC_MUTE → RESET_AMP → ENABLE_12V low, latched; also on /FAULT and before reset/OTA (A19). On V1.0 PVDD sense is on **IO4** (change 7).
- [ ] Over-temperature recovery in `SystemController::handleFault()`.
- [ ] Prepare the V1.3 pin map in `tas/main/tas_pins.h` behind a build option, so the same firmware runs on both (A17).

Record results (scope shots, numbers) in the review under the matching T-number, and tick the
item in its [open items summary](hw_review_2026-11-06.md#open-items).
