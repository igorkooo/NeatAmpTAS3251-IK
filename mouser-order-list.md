# Mouser order list: V1.0 bring-up and V1.3 build

Quantities assume **2 V1.0 boards** brought up and **2 V1.3 boards** assembled; scale them if you do more.
Written 2026-12-30.

**Status:** ✅ = part number taken from the project or confirmed in a listing. ⚠️ = standard part chosen from memory:
check value, size and voltage on Mouser before ordering.

**Sizes kept to a minimum:** hand-fitted SMD capacitors are all **1206** (1 µF, 100 nF, 10 nF, 22 nF) or **1210**
(10 µF). Off-board bodges (PVDD sense divider, pull-ups/downs) are all **through-hole**: an SMD cap on THT legs is
fiddly and cracks when the wires flex. Only the optional replacements (0402 / 0603) keep the size of the pads they replace.

## A. Order now: V1.0 bring-up

First check what is already on your boards. L7–L14 were never in the V1.0 BOM. If JLCPCB also left out through-hole parts
(C4/C54/C55, film caps C89–C103, CN1–CN3, headers), add them to this order.

### Needed before the first power-up (stages 0–4)

| Part | Mouser search | For | Per board | Order (2 boards) | Status |
|---|---|---|---|---|---|
| Shunt, 2.54 mm | TE 382811-8 | U13, U14, U15, H2 | 9 | 20 | ⚠️ |
| Resistor 10 kΩ ¼ W THT | Yageo MFR-25FBF52-10K | EN pull-up, RESET_AMP pull-down, SW2 pull-up, R55 | 4 | 10 | ⚠️ |
| Resistor 4.7 kΩ ¼ W THT | Yageo MFR-25FBF52-4K7 | ENABLE_12V pull-down (change 8) | 1 | 5 | ⚠️ |
| Resistor 100 kΩ ¼ W THT | Yageo MFR-25FBF52-100K | PVDD sense, change 12 | 2 | 5 | ⚠️ |
| Resistor 6.8 kΩ ¼ W THT | Yageo MFR-25FBF52-6K8 | PVDD sense (change 9) | 1 | 5 | ⚠️ |
| Resistor 1 kΩ ¼ W THT | Yageo MFR-25FBF52-1K | Stage 2b test | 1 | 5 | ⚠️ |
| Resistor 1 kΩ, 2–3 W | any | Discharging PVDD | – | 1 | – |
| Capacitor 100 nF 50 V X7R **1206** | Yageo CC1206KRX7R9BB104 | U4 input (change 13): laid over U4 from pin 3 (VIN) to pin 4 (GND), lead span 2.8 mm | 1 | 5 | ⚠️ |
| Capacitor 100 nF 50 V X7R **THT**, radial 2.54/5.08 mm | Kemet C320C104K5R5TA | PVDD sense divider (change 9), next to the 6.8 kΩ at U7 | 1 | 5 | ⚠️ |
| Capacitor 10 µF 50 V X7R 1210 | Samsung CL32B106KBJNNNE, or Murata GRM32ER71H106KA12L | V1.0: stacked on C38 / C39 at U4 (change 13). **Also covers V1.3 C20 / C68** | 2 (+2 on V1.3) | **10**, V1.0 + V1.3 | ✅ Samsung (was out of stock) / ⚠️ Murata |
| UART adapter, 3.3 V logic | any | Flashing V1.0 | – | 1 | – |
| Wire 30 AWG, Kapton tape | any | Bodges | – | 1 each | – |

### Needed from stage 5 (power stage on)

| Part | Mouser search | For | Per board | Order (2 boards) | Status |
|---|---|---|---|---|---|
| **Output inductor 10 µH** | **Coilcraft MA5172-AE** (994-MA5172-AE) | L8, L10, L12, L14 | 4 | **8** | ✅ |
| **Small heatsink 23 × 23 × 18 mm, adhesive tape** | **Aavid 374124B00035G** | U12 on V1.0 | 1 | **2** (3 with a spare) | ✅ |
| Fan, 40 mm, 5 or 12 V | any | Blowing on the heatsink | – | 1 | – |
| Dummy load 8 Ω 50 W | Arcol HS50 8R J | Stage 6 | – | 2 | ⚠️ |

### Needed before 35 V (stage 8)

| Part | Mouser search | For | Per board | Order (2 boards) | Status |
|---|---|---|---|---|---|
| **1 µF 100 V X7R 1206** | Samsung CL31B105KCHNFNE (in place of CL31B105KCHNNNE, out of stock) | PVDD bypass (change 6) | 2 | **15**, also covers V1.3 | ✅ |
| **Fuse 5 A slow-blow** | Littelfuse 0452005.MRL | F1 (change 10) | 1 | **5** | ✅ |
| Power supply | Mean Well UHP-500-36, set to 35 V | PVDD | – | 1, after stage 7 | ✅ |

### Optional

| Part | Mouser search | For | Per board | Status |
|---|---|---|---|---|
| 10 nF 50 V X7R **1206** | Yageo CC1206KRX7R9BB103 | C81 pop test (test 6): reaches across V1.0's 0603 pads. Same part as the V1.3 C81 alternative, order 5 for both | 1 | ⚠️ |
| 1 µF 10 V 0402 | Murata GRM155R61A105KE15D | C61, C67 (change 14) | 2 | ⚠️ |
| 499 Ω 0.1 % 0603 | Yageo RT0603BRD07499RL | R23–R26 (change 15) | 4 | ⚠️ |
| 100 kΩ 0.1 % 0603 | Yageo RT0603BRD07100KL | R27–R30 (change 15) | 4 | ⚠️ |
| 10 µH, second type | Coilcraft XGL1712-103MED | Inductor comparison (test 8) | 4 | ✅ part, but no Mouser listing found; DigiKey dropped it, Coilcraft sells it directly |

## B. V1.3

JLCPCB assembles the top side, so only these are bought separately.

| Part | Mouser search | For | Per board | Order (2 boards) | When | Status |
|---|---|---|---|---|---|---|
| **Heatsink** | **ATS-TI1OP-1099-C1-R1** | U12 on V1.3 only | 1 | **2** | Now is reasonable: single source, ~19 weeks once stock runs out | ✅ |
| M3 metal screw + washer | M3 × 8 with washer, or M3 × 6 | Heatsink (6 mm thread depth) | 2 | 10 | Any time | – |
| Thermal paste | any, not an insulating pad | U12 | – | 1 tube | Any time | – |
| Output inductors | MA5172-AE | L8, L10, L12, L14 | 4 | 8 | **After test 8** on V1.0 confirms the type | ✅ |
| 1 µF 100 V X7R 1206 | CL31B105KCHNFNE or CL31B105KCHNNNE | C80, C108, C109 | 3 | In the 15 above | Now | ✅ |
| 22 nF 50 V X7R 1206 | Yageo CC1206KRX7R9BB223 (or the J version in the BOM) | C81 | 1 | 5 | After test 6 (22 or 10 nF) | ✅ / ⚠️ K version |
| 10 nF 50 V X7R 1206 | Yageo CC1206KRX7R9BB103 | C81 alternative | 1 | In the 5 of list A (optional) | After test 6 | ⚠️ |
| 10 µF 50 V X7R 1210 | As in list A | C20, C68 | 2 | In the 10 of list A | With list A | ✅ |
| JST XH plugs 4-pin and 6-pin, crimps | XHP-4, XHP-6, SXH-001T-P0.6 | DSP board cables CN6, CN7, CN8 | 2 + 4 + 32 | 4 + 8 + 80 | With the DSP board | ⚠️ |

**Don't buy yet** the parts JLCPCB fits (TAS3251, LMQ66430, AP63203 …). Their stock plan is in the review,
[section E4](hw_review_2026-11-06.md#jlc-order).
