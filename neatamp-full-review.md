# NeatAmp TAS3251 (V1.3) + DSP Board (ADAU1466 + XU316) — Engineering Review

**Date:** 2026-12-23
**Scope:** Read-only review of both KiCad 10 projects (`KiCADv10/NeatAmp.kicad_pro`, `KiCADv10/DSP_Board/NeatAmp_DSP.kicad_pro`), live XML netlists, ERC/DRC reports, project design rules, and ESP32-S3 firmware pin map (`tas/main/tas_pins.h`). No design files were modified.

---

## Verdict: Will it work?

**Yes — electrically the hardware design is very likely to work on the bench**, with high engineering quality across both boards. Both PCBs are fully routed (**0 unconnected items** on both boards), the main amplifier board has **0 ERC violations** and **0 schematic parity issues**, and the critical V1.0–V1.2 defects (reversed Q1 P-FET, reversed D3/D5/LED1/LED2, missing ESP32 EN pull-up, I2C on strapping pins, C1 10 nF feed-forward cap, U3 feedback node) are all genuinely fixed in the live KiCad files.

**However, it will NOT work out of the box if you flash the current firmware**, and there are a few real items to clean up or validate before ordering:

1. **Blocking for bring-up (Firmware):** `tas/main/tas_pins.h` still uses the **V1.2 pin map** (e.g., I2C on IO0/IO45, LED SDI on IO8). On V1.3, I2C is IO47/IO21, PVDD_SENSE is IO8, and LEDs are IO46/IO3. Flashing current `tas/` firmware will fail to talk to the TAS3251/ADAU1466 and will not monitor PVDD.
2. **Must-do before first power-up (Assembly):** Main board bottom-side parts (`C108`, `C109`, `C80`, `C81`, `C20`, `C68`) are correctly set to `B.Cu` + `exclude_from_pos_files` and must be hand-soldered before applying 35 V (`C108`/`C109` are mandatory 1 µF PVDD bypass caps at the TAS3251 pins to keep ringing below 50 V).
3. **Important hardware/DFM checks before ordering:** Resolve or waive the dual-footprint inductor DRC errors on Main (expected by design if kept for testing), add missing silkscreen polarity/voltage labels (`+/-` on CN1, `13.2 V` on CN6, CN2/CN3 do-not-swap warning on DSP), and confirm `C1` stays DNP in the JLCPCB BOM/CPL.

---

## Automated Verification Summary

| Check | Main Board (`NeatAmp`) | DSP Board (`NeatAmp_DSP`) |
|---|---|---|
| KiCad CLI | v10.0.8 | v10.0.8 |
| Sheets checked | 6 (`/` + 5 subsheets) | 7 (all top-level sheets) |
| Components / Nets | 227 / 165 | 200 / 197 |
| ERC Violations | **0 errors, 0 warnings** | **3 errors**, 181 `pin_to_pin` warnings |
| DRC Errors | **12 errors** (4 `courtyards_overlap`, 8 `pth_inside_courtyard`) | **0 errors** |
| DRC Unconnected | **0** | **0** |
| DRC Warnings | 48 (26 `silk_over_copper`, 22 `silk_overlap`) | 141 (77 `silk_over_copper`, 60 `silk_overlap`, 4 `silk_edge_clearance`) |
| Schematic Parity | **0 issues** | Not run via CLI (multi-top-level-sheet limitation) |
| Ignored ERC rules | `footprint_filter`, `four_way_junction`, `simulation_model_issue`, `single_global_label` | Same 4 |
| Ignored DRC rules | `footprint_filters_mismatch`, `footprint_type_mismatch`, `missing_courtyard`, `track_not_centered_on_via`, `tuning_profile_track_geometries` | Same 5 |

### Explanation of ERC/DRC findings

- **DSP ERC 3 `pin_not_driven` errors (False positives — symbol pin-type issue, wiring is intact):**
  - `U11.5` (M95M01 `MOSI`, Input) is connected to `U4.27` (ADAU1466 `MOSI_M/MP1`).
  - `U11.6` (M95M01 `SCK`, Input) is connected to `U4.28` (ADAU1466 `SCL_M/SCLK_M/MP2`).
  - `U7.6` (W25Q64JV `CLK`, Input) is connected to `U5.5` (XU316 `X0D10`).
  - Both U4 and U5 symbols classify these pins as bidirectional/unspecified rather than output. Updating the symbol pin types would clear the errors cleanly, though the electrical netlist is correct.
- **Main DRC 12 errors (Expected by design):**
  - All 4 `courtyards_overlap` and 8 `pth_inside_courtyard` errors are the overlapping dual inductor footprint pairs (`L7/L8`, `L9/L10`, `L11/L12`, `L13/L14`) placed intentionally to evaluate THT (MA5172-AE) vs SMD (XGL1712). Note this clearly in fab comments so the fab does not flag it as an error; delete the unused set in a future revision.
- **DSP `silk_edge_clearance` (4 warnings):**
  - `CN6` and `CN7` RCA jack silkscreen clipped at the board edge (cosmetic/expected for edge-mounted connectors).

---

## Verified Critical Circuits (Live Netlist Audit)

### Main Board (`NeatAmp` V1.3)

| Block | Verified State in Live Netlist / PCB | Status |
|---|---|---|
| Power Entry & Protection | `CN1` -> `F1` (`0452005.MRL` 5 A slow-blow) -> `Q1` (`E38P100KH` P-FET: pins 1-3 Source = `PVDD`, pins 5-9 Drain = `Q1_D`). `D1` (`MMSZ15T1G`) clamps Vgs (`K` to `PVDD`, `A` to `Q1_G`). `D2` (`SMCJ36A`) TVS across `PVDD`/`GND`. | Pass |
| OR-ing Diodes & LEDs | `D3`/`D5` (`SS34`, pad 1=`K`): cathode on `+5V`, anodes on USB (`C46_P2`) / `5V_PVDD`. `LED1`/`LED2` (`KT-0603R/Y`, pad 2=`K`): cathodes on `TAS_FAULT`/`TAS_CLIP`, anodes on resistors to `3.3V`. | Pass |
| U1 (+13.2 V Buck) | `LMQ66430MC3RXBRQ1`, `R3=100k` / `R6=8.2k` -> **13.195 V**. `C1` (10 nF) is marked **`dnp`** in both schematic and PCB (`attr=smd dnp`). `GOOD_13.2V` on pin 14. | Pass |
| U2 (12 V_GVDD LDO) | `TPS7A4701RGWR`: grounded programming pins `6P4V1`+`3P2V`+`0P8V`+`0P2V` -> `1.4 + 10.6` = **12.0 V**. `R55` (10 kΩ) in series with `EN` from `ENABLE_12V`. | Pass |
| U3 (+5 V Buck) | `LMQ66430MC3RXBRQ1`, `R8=49.9k` (from **`5V_PVDD`** before D5) / `R9=12.4k` -> **5.024 V** (~4.6 V on `+5V` after D5). | Pass |
| U4 (3.3 V Buck) | `AP63203WU-7`, fed from `+5V`, output `3.3V`. | Pass |
| U5 (+3.3 VA LDO) | `TPS7A2033PDBVR` (SOT-23-5), `AGND` pin 2, `ENABLE_3.3V` pin 3, output `+3.3VA`. *(Note: some older review prose mistakenly referred to U5 as TPS7A4701; U2 is TPS7A4701, U5 is TPS7A2033.)* | Pass |
| ESP32-S3 (`U6`) | `EN` pull-up `R52` (10 kΩ) to `3.3V` + `C48` (1 µF). `PVDD_SENSE` divider `R53=100k` / `R54=6.8k` + `C70=100nF` on `IO8` (`35V -> 2.23V`). I2C moved to `IO47` (SDA) / `IO21` (SCL). LEDs moved to `IO46` (SDI) / `IO3` (CKI). | Pass |
| TAS3251 (`U12`) | `C108`/`C109` (1 µF 100 V X7R), `C80` (1 µF), `C81` (22 nF), `C20`/`C68` (10 µF) all on `B.Cu` with `exclude_from_pos_files`. `R38` (10 kΩ) on `F.Cu` to GND; `R56` (0 Ω) on `B.Cu` marked `dnp`. `R39`/`R40` (22 Ω) marked `dnp`. `ADR` (pin 46) routed via `R42`/`CN12.13`. | Pass |

### DSP Board (`NeatAmp_DSP` rev 0.1)

| Block | Verified State in Live Netlist / PCB | Status |
|---|---|---|
| Power Input & OR | `CN1` (`13.2V`) -> `D3` (`SS34`) -> `+VIN_SYS`. Standalone USB: `CN4` -> `F1` (0.5 A) -> `D1` (`SMF5.0A`) -> ferrite -> `USB_5V` -> `JP1` -> `U19` (`TPS22918DBVR` slew-limited load switch) -> `D2` (`SS34`) -> `+VIN_SYS`. | Pass |
| Buck Converters | `U1` (`AP63203` -> `3.3V`), `U2` (`AP63201`, `49.9k/100k` -> **1.199 V**), `U3` (`AP63201`, `12.4k/100k` -> **0.899 V**). `U2`/`U3` enabled via `BUCK_EN` (`R7=10k`/`R8=10k` from `3.3V`, starts after 3.3V rises). | Pass |
| LDO & Reset Supervisors | `U8` (`TLV75518PDBVR`) `3.3V` -> `+1V8`. `U9` (`TPS3808G01`) watches `+0V9` via `10k/10k` (**0.810 V** trip), drives `XU_RST_N`, `~MR = DSP_RESET`. `U12` (`TPS3808G01`) watches `+1V2` via `12k/6.8k` (**1.120 V** trip), drives `ADAU_RESET_N`, `~MR = DSP_RESET`. | Pass |
| XU316 Boot Flash | `U7` (`W25Q64JVSSIQ`), `R1` (10 kΩ) pull-up on `QSPI_CS` only. **No pull-ups on `QSPI_D0–D3`** (correct: preserves QSPI boot mode). | Pass |
| USB-C & Isolation | `CN4`: `R44`/`R45` (5.1 kΩ) on `CC1`/`CC2` to `GND_USB`. `U18` (`USBLC6-2P6`) ESD on `USB_C_D±`. `U10` (`ISOUSB211DPR`) separates `GND_USB` from `GND`. `JP2` bridges grounds for standalone mode only. | Pass |
| S/PDIF I/O | Optical RX `U6` (`PLR237`) & TX `U13` (`PLT237`); coax RX/TX isolated via `T1` (`H1102NLT`); `U15` (`SN74LVC1G3157`) selects optical/coax via `SPDIF_SEL` (pull-down `R27=10k`). | Pass |
| Top-side Only Check | 0 footprints on `B.Cu`. | Pass |

---

## Cross-Board Interconnect Check (Main <-> DSP)

All three board-to-board headers match pin-for-pin for straight 1:1 JST XH cables:

| Cable | Main Header | DSP Header | Pin-by-Pin | Safety Notes |
|---|---|---|---|---|
| Power (4-pin XH) | `CN6` | `CN1` | 1,2: `+13.2V` -> `D3`; 3,4: `GND` | Unique 4-pin key; cannot swap with CN7/CN8 |
| Control (6-pin XH) | `CN7` | `CN2` | 1: `GND`, 2: `3.3V` / **NC**, 3: `DSP_RESET`, 4: `DSP_SDA`, 5: `DSP_SCL`, 6: `DSP_SELFBOOT` | Same 6-pin XH as CN8; DSP leaves pin 2 NC so a swapped cable will not back-power DSP rails |
| I2S Audio (6-pin XH) | `CN8` | `CN3` | 1: `GND`, 2: `+5V` / **NC**, 3: `MCLK`, 4: `LRCK`, 5: `SCLK`, 6: `SDIN` | Same 6-pin XH as CN7; DSP leaves pin 2 NC |

---

## Firmware Pin Map Mismatch (`tas/main/tas_pins.h`)

| Signal | `tas_pins.h` (V1.2 — stale) | Live V1.3 Schematic (`U6`) | Impact |
|---|---|---|---|
| `TAS_PIN_I2C_SDA` | `GPIO_NUM_0` | **`IO47`** | I2C bus dead |
| `TAS_PIN_I2C_SCL` | `GPIO_NUM_45` | **`IO21`** | I2C bus dead |
| `TAS_PIN_DSP_RESET` | `GPIO_NUM_47` | **`IO48`** | Cannot reset DSP |
| `TAS_PIN_DSP_SELFBOOT` | `GPIO_NUM_48` | **`IO14`** | Wrong pin |
| `TAS_PIN_AMP_ADDRESS` | `GPIO_NUM_12` | **`IO13`** | Wrong pin (also verify TAS3251 I2C address on bench, 0x48 vs 0x4A) |
| `TAS_PIN_PVDD_SENSE` | *(commented out)* | **`IO8`** (ADC1_CH7) | No mains-off pop-free mute |
| `TAS_PIN_STATUS_LED_SDI` | `GPIO_NUM_8` | **`IO46`** (via `R18`) | Collides with PVDD_SENSE! |
| `TAS_PIN_STATUS_LED_CKI` | `GPIO_NUM_9` | **`IO3`** (via `R17`) | LEDs won't update |

---

## Direct PCB Layout Inspection (Copper, Thermal Vias, Decoupling, SI)

Inspected directly from `KiCADv10/NeatAmp.kicad_pcb` (1,265 track segments, 415 vias, 79 zones) and `KiCADv10/DSP_Board/NeatAmp_DSP.kicad_pcb` (1,546 track segments, 305 vias, 12 zones).

### Power/Ground Planes & High-Current Paths
- **Main (`NeatAmp`):** Solid `In1.Cu` `GND` plane with an isolated `AGND` region around the `U12` DAC/filter and `U5` analog LDO. `In2.Cu` splits cleanly between `PVDD`, `GND`, and `3.3V` lanes. High-current amplifier nodes (`OUTA±`, `OUTB±`, `A±`, `B±`, `PVDD_U12_A/B`, `PVDD_Q1_S`, `Q1_DRAIN`, `SW_U1`, `SW_U3`) are routed as heavy **2 oz copper pours**. `PVDDLMQ` / `+13.2V` / `5V_PVDD` / `+5V` use `1.02 mm` median width tracks.
- **DSP (`NeatAmp_DSP`):** Clean `In1.Cu` split between `GND_PLANE` and `GND_USB_PLANE` (isolation gap under `U10`). `In2.Cu` carries `PWR_3V3`, `PWR_USB_5V`, `PWR_1V2`, and `PWR_0V9` islands. Buck switching nodes (`Net-(U1-SW)`, `U2-SW`, `U3-SW`) are all very tight (`4.8–5.6 mm` total length) on `F.Cu` with `1.0 mm` copper. `+VIN_SYS` uses `1.0 mm` median width (`0.5–1.0 mm`).

### High-Speed / Differential Pairs (DSP Board)
- `USB_D+` / `USB_D-` (ISOUSB211 to XU316): **6.7 mm vs 6.6 mm** (0.1 mm skew), `F.Cu` only, `0.20 mm` width.
- `USB_C_D+` / `USB_C_D-` (CN4 to ISOUSB211): **8.9 mm vs 7.9 mm** (1.0 mm skew), `F.Cu` only, `0.25 mm` width.

### Decoupling Placement Distances (Nearest Pad to IC Pin)
- **Main:** `C108` (`B.Cu`) → `U12.40` (PVDD_A): **0.58 mm**; `C109` (`B.Cu`) → `U12.35` (PVDD_B): **0.48 mm**; `C110` (`F.Cu`) → `U4.3` (VIN): **1.32 mm**; `C61` (`F.Cu`) → `U12.56` (DAC_AVDD): **1.39 mm**; `C80` (`B.Cu`) → `U12.23`: **2.43 mm**; `C81` (`B.Cu`) → `U12.24`: **2.72 mm**.
- **DSP:** `C10` → `U5.31`: **1.49 mm**; `C29` → `U5.22` (PLL): **2.12 mm**; `C9` → `U5.17`: **2.50 mm**; `C31`/`C39`/`C48` (buck input caps) → `U1`/`U2`/`U3` pin 3: **4.08–4.57 mm**.

### Thermal & GND Vias Under Key ICs
- **DSP `U4` (`ADAU1466`):** **16 embedded GND thru-hole vias** in exposed pad `#73` (excellent).
- **DSP `U5` (`XU316`):** **9 embedded GND thru-hole vias** in exposed pad `#65` (good).
- **DSP `U1`/`U2`/`U3` (`AP6320x`):** 5–7 GND vias within 6 mm of each regulator (good).
- **DSP `U10` (`ISOUSB211`):** 4 `GND` + 4 `GND_USB` + 4 `3.3V` + 2 `USB_5V` vias right around the body.
- **Main `U6` (`ESP32-S3`):** 16 `GND` vias within 6 mm (excellent).
- **Main `U2` (`TPS7A4701`):** 4 `GND` vias directly inside exposed pad `#21` (good).
- **Main `U12` (`TAS3251`):** 2 embedded M3 GND heatsink mounting holes + 6 `GND` vias near body center (top-side heatsink is the primary thermal path).
- **Main `U1` & `U3` (`LMQ66430`, 2.2 MHz bucks) — Minor finding:** **0 GND vias inside exposed pad `#15`**, with only **2 GND vias within 6 mm of `U1`** and **1 within 6 mm of `U3`**. They rely on `F.Cu` GND pours (`GND_BUCK_U1`/`U3`) stitched to `B.Cu` pours and `In1.Cu` slightly farther out. Adding more local GND stitching vias right beside `U1`/`U3` is a worthwhile improvement in a future spin (especially for `U1`, which feeds both `12V_GVDD` and the DSP board via `CN6`).

---

## Stackup, Vias & DFM Observations

| Parameter | Main Board (4L, 2 oz outer) | DSP Board (4L, 1 oz outer) | Assessment |
|---|---|---|---|
| Outer / inner copper | 0.070 mm / 0.0152 mm | 0.035 mm / 0.0152 mm | Matches JLC04162H-7628 stackup |
| Min track / clearance | 0.16 / 0.16 mm | 0.10 / 0.10 mm | Within JLCPCB 4L limits (2 oz / 1 oz) |
| Via sizes used (OD/drill) | `1.016/0.508` (224), `0.82/0.30` (191) | `0.60/0.30` (234), `0.45/0.25` (69), `0.80/0.40` (2) | Main has generous 0.254+ mm ring. DSP's 69× `0.45/0.25` mm vias sit at **0.10 mm** radial annular ring (acceptable on JLC 4L 1 oz standard table, zero margin — 0.20 mm drill / 0.45 mm OD gives 0.125 mm if respun) |
| Copper to edge | 0.30 mm | 0.30 mm | Good |

---

## Prioritized Recommendations ("Places to Make It Better")

### P0 — Before First Power-Up / Ordering
1. **Update `tas/main/tas_pins.h` and power-sequencing logic** to the V1.3 pin map above, and enable `TAS_PIN_PVDD_SENSE` (ADC1_CH7 on `IO8`) for pop-free mute on mains-off.
2. **Confirm JLCPCB BOM/CPL DNP exclusions** in the upload preview:
   - Main: `C1`, `R39`, `R40`, `R56` must be **DNP**.
   - Main bottom-side parts (`C108`, `C109`, `C80`, `C81`, `C20`, `C68`) must be hand-soldered **before** first power-up.
3. **Add missing critical silkscreen labels:**
   - Main: `+` / `−` at `CN1` (PVDD input), `13.2V` at `CN6`, strapping-pin warning at `CN12` (`IO0`/`IO45`).
   - DSP: clear `CTRL` / `I2S` (and "do not swap") labels at `CN2`/`CN3`, pin 1 mark on `CN5` (JTAG, 1.8 V XTAG4 only), `JP1`/`JP2` standalone-mode labels.

### P1 — High-Value Improvements (Next Spin or Polish)
4. **Resolve the 3 DSP ERC `pin_not_driven` errors** by setting `U4.27/28` and `U5.5` symbol pin types to `Output` (or `Bidirectional` if preferred) so ERC stays strictly 0 errors going forward.
5. **Clean up silkscreen warnings** (48 on Main, 141 on DSP) and move `R10` ~0.3 mm on Main so its courtyard does not cross the `U12` heatsink outline.
6. **Main `U1`/`U3` (`LMQ66430`) local GND stitching vias:** add 4–6 GND vias closer to `U1` and `U3` (currently 0 in pad `#15`, only 2 / 1 within 6 mm) to improve thermal spreading into `In1.Cu` and tighten 2.2 MHz switching return paths.
7. **DSP 0.45/0.25 mm vias:** switch future fan-out vias to `0.45/0.20 mm` (0.125 mm ring) for extra fabrication yield margin on 1 oz 4L.
7. **ADAU1466 `SPDIF_IN` AC coupling:** add an optional 100 nF series cap between `U15.A` and `U4` `SPDIFIN` (datasheet recommends AC coupling; optical path is currently DC-coupled).
8. **Doc hygiene:** update references in `hw_review_2026-11-06.md` / `README.md` that mistakenly mention `U5` as `TPS7A4701` (actual: `U2` = `TPS7A4701`, `U5` = `TPS7A2033`).

### P2 — Bench Validation Priorities
9. **Main board:** check `PVDD` inrush against `F1` (`0452005.MRL`), `SPK_OUTx` overshoot (< 50 V), `U1` (`+13.2V`) load step without `C1`, `TAS3251` I2C address (`0x48` vs `0x4A`), and mains-off pop/click.
10. **DSP board:** verify `+0V9` load-step dip stays inside `0.855–0.945 V` (500 kHz `AP63201` transient response is the tightest margin rail), `U10` (`ISOUSB211`) temperature under sustained HS USB load, `W25Q64JV` boot with `xflash`, and coax S/PDIF levels (`0.5 Vpp` into 75 Ω).
11. **ADAU1466 firmware note:** ensure `SPDIF_TX_PIN` (`0xF798`) bit 4 = 1 (pull-down on `SPDIFOUT`) so `U13`/`U14` never float at mid-rail during boot.
