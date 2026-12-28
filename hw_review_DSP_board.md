# NeatAmp DSP board – Hardware Review

**Started:** 2026-11-25 (power architecture in the main review); split into this file 2026-11-30
**Scope:** KiCad 10 project `KiCADv10/DSP_Board/NeatAmp_DSP.kicad_pro` (ADAU1466 + XU316-1024-QF60B, rev 0.1), cross-checked against the datasheets in `Datasheets/`
**Related:** main-board review [hw_review_2026-11-06.md](hw_review_2026-11-06.md) (CN6/CN7/CN8 on the main board, 3.3 V budget [P2-10](hw_review_2026-11-06.md#p2-10)); board overview [KiCADv10/DSP_Board/README.md](KiCADv10/DSP_Board/README.md)
**Ordering:** JLC settings (stackup JLC04161H-7628, ENIG, 0.25 mm vias, USB 90 Ω impedance) and the parts that need Global Sourcing are in the main review, [E. JLCPCB ordering checklist](hw_review_2026-11-06.md#jlc-order).

Item IDs: **D** = DSP board. The old IDs from the main review (A24, A27) are kept in brackets.

---

<a id="open-items"></a>

## 📋 Open items summary (as of 2026-12-23)

<a id="d1"></a>

in - [ ] D1. **Board skeleton (was A27, 2026-11-26):** new KiCad project `KiCADv10/DSP_Board/NeatAmp_DSP.kicad_pro`. **Status 2026-12-22:** outline, 5 standoffs and cut-outs done; shared holes on GND except MH4 ([README](KiCADv10/DSP_Board/README.md#mounting-holes-to-gnd)). Still open: standoff height vs the C4 can and the main CN7 XH plug.
  - **Board:** 4 layers, 1.6 mm, **1 oz** outer copper (main board is 2 oz), JLC rules 0.1 mm min track/space.
  - **Coordinates:** the same XY coordinates as the main board, so its MH1/MH2/MH3 sit exactly over main MH2 (corner), MH5 (mid-top) and MH6 (middle). The duplicate "MH2" references on the main board were renamed MH5/MH6.
  - **4 standoffs (2026-11-27):** a 4th hole was added for stability, DSP **MH4 = main MH7 at (65.6, 92.5)** (bottom-left; placed at 65.5 in KiCad, moved 0.1 mm right so the 7 mm pad keeps the 0.3 mm edge clearance on both boards). MH6 / DSP MH3 moved from x 86 to **(103, 92.5)** for a wider base. DSP CN2 moved from x 72 to **80** to clear MH4. Top-left corner rounded with R 4.572 mm, same as the main board (also on the main board's Dwgs.User outline).
  - **Outline extended (2026-12-05):** the lower part (x 61.7–111.4) now runs down to the main board's bottom edge (y 150.4): **71.3 × 124.3 mm**, bottom-left corner R 4.572 mm, **5th standoff MH5 = main MH3 (65.702, 146.277)**. Cut-outs: Ø 20 mm hole for C4 (18 × 40 mm can), notch to the left edge for SW1/SW2, notch to the bottom edge for the CN1 screw terminal. Main-board Dwgs.User outline updated. → [README](KiCADv10/DSP_Board/README.md#outline-cut-outs)
  - **Connectors:** CN1 power (to amp CN6), CN2 control (to amp CN7), CN3 I²S (to amp CN8), wired with straight XH cables, pin 1 to pin 1. CN3 pin 2 (amp +5V) is not connected (A26).
  - **On the main board:** the DSP outline is drawn on Dwgs.User for placement checks.
  - **XU316 boot/debug added (2026-11-30):** U7 W25Q64JVSSIQ QSPI flash (C83140) + R1 CS pull-up + C2, Y1 24 MHz 12 pF (C70590) with Rd 680 Ω / Rf 1 MΩ / 2 × 22 pF, CN5 xSYS2 JTAG 2×5 1.27 mm (C41376037, VREF +1V8) + C5. Details and the remaining XU316 to-do list: [DSP board README](KiCADv10/DSP_Board/README.md#xu316-boot-flash-crystal-and-jtag).
  - **XU316 1.8 V and reset added (2026-11-30):** U8 TLV75518PDBVR LDO 3.3 V → +1V8 (C2877863) with C6–C11; U9 TPS3808G01QDBVRQ1 supervisor (C130062) sensing +0V9 via R5/R6 (0.81 V, 20 ms), ~MR = DSP_RESET, R4 pull-up to +1V8, C12. → [DSP board README](KiCADv10/DSP_Board/README.md#xu316-18-v-rail-and-reset)
  - **Open:** standoff height (≥ 15 mm to clear headers with shunts and XH plugs); access to what sits under it: CN4, CN5, CN9–CN12, U6's U.FL antenna cable (SW1/SW2 moved to the bottom-left edge, now outside).

<a id="d2"></a>

- [x] ~~D2. **Own regulators from +VIN (5–13.2 V; was +5V_IN, from main +13.2V since 2026-12-05; was A24, DSP side):** AP63203 (3.3 V), 2 × AP63201 (1.2 V, 0.9 V), LDO (1.8 V), sequenced through EN. Parts U1–U3 placed (2026-11-27); 1.8 V LDO done ([D4](#d4)). Design: [power architecture](#power-architecture).~~ **Done:** schematic, placement and routing (2026-12-21). Bench: [D7](#d7).
  - [x] ~~**Schematic done 2026-12-02** (Power DC sheet, now A3): L6–L8 **SLO0630H6R8MTT 6.8 µH shielded (C207841, = amp L5)**; FB U2 49.9 k/100 k → 1.199 V, U3 12.4 k/100 k → 0.899 V, Cff 100 pF; EN U2/U3 from 3.3V via 10 k/10 k (on at ≈ 2.36 V); U1 EN = VIN; BST 100 nF; per buck 10 µF + 100 nF at VIN; out 4 × 10 µF (3.3V, +1V2) / 6 × 10 µF (+0V9) + 100 nF; C58 47 µF bulk at CN1; outputs labelled `+1V2` / `+0V9`. **No new LCSC part.** Netlist checked, Power DC ERC: only pin-type warnings of the easyeda2kicad AP63201 symbol and `+1V2` not driven (no PWR_FLAG, same as 3.3V). → [README](KiCADv10/DSP_Board/README.md#buck-converters-u1u3-2026-12-02)~~
  - [x] ~~PCB: Update PCB from Schematic (C30–C58, L6–L8, R7–R14), place per the README layout rules. `+1V2` still has no load until ADAU1466 DVDD is wired (D5).~~ Placed and routed; `BUCK_EN` and `+VIN_SYS` to U2 finished 2026-12-21.

<a id="d3"></a>

- [x] ~~D3. **XU316 boot flash, crystal and JTAG (2026-11-30):** U7 W25Q64JVSSIQ (C83140) on the fixed QSPI boot pins, R1 CS_N pull-up, C2; Y1 24 MHz 12 pF (C70590) with R3 680 Ω, R2 1 MΩ, C3/C4 22 pF; CN5 xSYS2 JTAG 2×5 1.27 mm (C41376037), VREF = +1V8, C5. → [findings](#xu316-findings)~~

<a id="d4"></a>

- [x] ~~D4. **XU316 1.8 V rail and reset (2026-11-30):** U8 TLV75518PDBVR (C2877863), C6–C11; U9 TPS3808G01QDBVRQ1 (C130062) on `+0V9` via R5/R6 (0.81 V, 20 ms), ~MR = DSP_RESET, R4 pull-up to +1V8, C12. Open: `+0V9` label on U3 (D2). → [findings](#xu316-findings)~~

<a id="d5"></a>

- [x] ~~D5. **Remaining schematic:**~~ **Done:** schematic complete, ERC 0 errors (2026-12-21).
  - **Checked against the XMOS USB Audio reference schematic (2026-12-01, XMS0021 1V1, kept local, not in git).** Pin-level list: [README – XU316: what the schematic still needs](KiCADv10/DSP_Board/README.md#xu316-what-the-schematic-still-needs).
  - [x] ~~XU316 power pins: 12 × VDD + PLL_AVDD (pin 22, 0 Ω/ferrite option) on `+0V9` with 7 × 100 nF + 22 µF; VDDIOL/R/T (8/38/52) and USB_VDD33 (30) on 3.3V with 4 × 100 nF; exposed pad (pin 65) to GND. **Ferrites (2026-12-01), same parts as the main board:** L3 BLM18KG601SN1D + C29 1 µF on PLL_AVDD (`XU_PLL_AVDD`), L4/L5 BLM18KG601SN1D 3.3V → ADAU1466 AVDD (pin 7) / PVDD (pin 15) (`ADAU_AVDD`/`ADAU_PVDD`), L2 BLM31PG121SN1L CN4 VBUS (`USB_VBUS`) → `USB_5V`. Pin decoupling for AVDD/PVDD still open.~~
  - [x] ~~USB-C CN4: A6+B6 → USB_DP (pin 29), A7+B7 → USB_DM (pin 28), no series R; CC1/CC2 5.1 kΩ each to GND; SBU open; low-cap ESD array; VBUS: PTC → TVS → ferrite. VBUS_DET divider on X0D37 (pin 44) only if self-powered without the isolator.~~
  - [x] ~~XU316 I²S master to the ADAU1466 (3.3 V right-side pins): MCLK from the application PLL X1D11/APLLOUT (pin 14) looped into X0D35 (pin 41), BCLK X0D36 (43), LRCLK X0D37 (44), SDATA X0D38 (45), optional SDIN X0D39 (47); 0 Ω + footprint for a fallback MCLK oscillator.~~ Pins changed since: see the [README pin table](KiCADv10/DSP_Board/README.md#xu316-i2s-pins).
  - [x] ~~ADAU1466: supplies (VDRIVE → GND, DVDD from U2), PLL filter, crystal or MCLK, RESET (supervisor or DSP_RESET), SELFBOOT EEPROM, serial ports to CN3, SPDIF_IN from U6.~~
  - [x] ~~I²C pull-ups on this board's 3.3 V (main review CN6 note).~~
  - [x] ~~ERC: set the pin types in the XU316 symbol (all "unspecified" from easyeda2kicad) to clear the pin-type warnings.~~ Not needed: the 180 `pin_to_pin` warnings were checked one by one and are intended (2026-12-21).

<a id="d6"></a>

- [ ] D6. **Layout:** **Status 2026-12-22:** routing complete, DRC 0 errors / 0 unconnected, 146 silk warnings. Still open: the silkscreen items below (the board has no board-level silk text yet; the README also asks for the JP1/JP2 mode labels), silkscreen cleanup and the `kct` DFM check ([README actions 5, 7](KiCADv10/DSP_Board/README.md#actions-before-ordering)).
  - [x] ~~U7 and R1 close to the XU316 QSPI pins; keep QSPI_CLK short.~~
  - [x] ~~Y1, C3, C4, R2, R3 tight at XIN/XOUT (pins 15/16), guarded by GND.~~
  - [x] ~~C9/C10/C11 at XU316 pins 17/26/31; VDD decoupling spread around the chip with a short GND return to the exposed pad.~~
  - [x] ~~PLL_AVDD filter close to pin 22.~~
  - [x] ~~USB D+/D− as a 90 Ω differential pair.~~
  - [x] ~~Many vias from the exposed pad to GND, few other vias under the chip (datasheet appendix I).~~
  - [ ] CN5 reachable with the board on its standoffs; pin 1 marked on the silkscreen.
  - [ ] Silkscreen: CN2/CN3 labels (6-pin XH, don't swap the cables; main A26).
  - [ ] Silkscreen: JP1/JP2 standalone-mode labels; CN5 note "1.8 V XTAG4 only" ([full review](neatamp-full-review.md) P0-3, 2026-12-23).
  - [ ] ERC: the 2026-12-23 review reports 3 `pin_not_driven` errors (U11.5 MOSI, U11.6 SCK, U7.6 CLK: their drivers on U4/U5 are bidirectional/unspecified pins). `kicad-cli` on the root sheet shows 0, so check in the GUI (opened through the project). If they show up, set U4.27/U4.28 and U5.5 to Output or Bidirectional.
  - [ ] Optional for the next spin: the 69 × 0.45/0.25 mm vias have exactly JLC's minimum 0.10 mm ring; 0.45/0.20 mm gives 0.125 mm.

<a id="d7"></a>

- [ ] D7. **Bench tests (first board):**
  - [ ] Rails 3.3 / 1.2 / 0.9 / 1.8 V, start-up order on a scope, XU_RST_N released ~20 ms after `+0V9`.
  - [ ] 0.9 V load-step dip with a heavy XU316 load: must stay within 0.855–0.945 V.
  - [ ] XU316 boots from U7 after `xflash`; JTAG with the XTAG4 at 1.8 V.
  - [ ] USB enumeration as UAC2 on macOS / Windows / Linux; I²S to the ADAU1466; DFU update over USB-C.
  - [ ] ADAU1466 program: `SPDIF_TX_PIN` (0xF798) bit 4 = 1 (pull-down on SPDIFOUT) so U13/U14 never float at mid-rail during boot.
  - [ ] DSP_RESET from the ESP32 resets both chips; no back-powering while the main board's PVDD is off.
  - [ ] Standalone: current from USB at full load (target ≤ 450 mA), inrush at plug-in; on NeatAmp with JP1/JP2 open: no hum change when the PC is plugged in, DC/AC between PC GND and amp GND.

<a id="d8"></a>

- [x] ~~D8. **Standalone power from USB-C (2026-12-01):** the board must also work alone as a USB-C → I²S converter, powered from CN4. VBUS: 100 nF → PTC (≈ 0.5 A hold) → 5 V TVS → ferrite → `USB_5V` → JP1 → slew-controlled load switch (e.g. TPS22918) → **Schottky OR** (SS34 on each input) → `+VIN_SYS` feeds U1–U3 (rename from `+VIN`). **Changed 2026-12-05:** with the NeatAmp input now 13.2 V the TPS2116 mux (≤ 5.5 V) is out; the diode OR is enough because 13.2 V always wins, D_B blocks back-feed into VBUS and D_A blocks USB → main +13.2V. Keep C58 and the buck input caps behind the load switch (USB ≈ 10 µF limit). Budget ≈ 0.4 A at 5 V → USB 2.0 port OK with little margin, `bMaxPower` 500 mA. → [README](KiCADv10/DSP_Board/README.md#standalone-operation-powered-from-usb-c)~~ **Done:** schematic and PCB routed (2026-12-21). Bench: [D7](#d7).

<a id="d9"></a>

- [x] ~~D9. **USB ground loop (2026-12-01):** on NeatAmp the PC ground (USB) and the amp ground (earthed PSU) meet on this board. **Decision proposal: isolate the USB with a TI ISOUSB211** (USB 2.0 isolator incl. High Speed 480 Mbps; side 1 from VBUS, side 2 from 3.3V, no isolated DC/DC needed) and keep CN1/CN2/CN3 non-isolated. Rejected alternative: isolating I²S/I²C/power to the amp (isolated 2 W DC/DC + 3 isolators, isolator jitter on the TAS3251 MCLK/BCLK, DC/DC noise across the barrier). `GND_USB` island for CN4/ESD/CC/VBUS/isolator side 1 with ≥ 2 mm gap; JP2 joins GND_USB to GND for standalone mode (with JP1). Optional Y-cap across the barrier for EMC. → [README](KiCADv10/DSP_Board/README.md#ground-loop-and-galvanic-isolation)~~ **Done:** schematic and PCB routed (2026-12-21). Bench: [D7](#d7).
  - [x] ~~Decision taken: U10 **ISOUSB211DPR (C5772877)** added to the USB sheet as datasheet Fig. 8-6 (internal LDOs), with C13–C28 decoupling, EQ pins to ground, CDPENZ high. CN4 D+/D− → `USB_C_DP/DM` → U10 → `USB_DP/DM` → U5 pins 29/28; CN4 GND → `GND_USB` (new `NeatAmp:PWR_GND_USB` symbol); U10 V1OK → `VBUS_DET` → U5 X0D37 pin 44 (VBUS detection, no divider). Netlist checked (2026-12-01).~~
  - [x] ~~Still open: CN4 VBUS → PTC → TVS → ferrite → `USB_5V`, CC 5.1 kΩ ×2, ESD on `USB_C_DP/DM`, CN4 shield, JP1/JP2; U10 thermal (≈ 0.96 W worst case) and creepage in layout.~~ All placed and routed (2026-12-10 … 2026-12-21); U10 temperature is a bench check ([D7](#d7)).

<a id="d10"></a>

- [ ] D10. **S/PDIF in/out, optical + coax (2026-12-05):** on the DSP ADAU1466 sheet. Out: U4 SPDIFOUT → R23 → U13 PLT237/T10WH (C17296340) and U14 SN74LVC1G34 (C840096) → R24/R25 240/100 Ω (71 Ω, 0.5 Vpp into 75 Ω) → C96 → T1 TX → CN6 RCA. In: CN7 RCA → T1 RX → R26 75 Ω → C99 → U15 SN74LVC1G3157 (C10426) B2; U6 optical → B1; U15 A → U4 SPDIFIN; select = U4 MP9 (`SPDIF_SEL`, R27 pull-down = optical). T1 Pulse H1102NLT (C18584), 1.5 kVrms, isolates both RCA shells (C97/C98 10 nF to GND for RF only). Footprints placed (2026-12-05): U13, CN6, CN7 on the **top edge** between MH1 and MH2, T1 next to CN7 (cable side towards the RCAs), U14/U15 and the small parts just below them; DRC: no new errors. ADAU1466 limits (18–192 kHz S/PDIF, BCLK ≤ 24.576 MHz) in the [README](KiCADv10/DSP_Board/README.md#adau1466-audio-io-limits).
  - [x] ~~PCB checked against the schematic netlist 2026-12-05: 160 symbols ↔ footprints, values, footprint links and all pad nets match (incl. +5V_IN → +VIN); DRC has no new errors (silk warnings only at the edge connectors). Note: `kicad-cli pcb drc --schematic-parity` reports every footprint as "extra" with this multi-top-level-sheet project. That's a CLI limitation, so run F8 in the GUI once to confirm.~~
  - [ ] Firmware: set SPDIF_TX_PIN (0xF798) bit 4 = 1 (SPDIFOUT pull-down) so U13/U14 never see a mid-rail input.
  - [x] ~~Layout: route the S/PDIF nets short over GND; keep GND copper off T1's cable side and the RCA shells (except C97/C98).~~ Routed (2026-12-21).
  - [ ] Bench: coax out 0.5 Vpp ± 20 % into 75 Ω; coax in locks from 0.2 Vpp; optical and coax at 44.1/48/96/192 kHz; MP9 switching; no hum with a coax cable to an earthed device.
  - [ ] Optional: 100 nF between U15 A and SPDIFIN (datasheet asks for AC coupling; the optical path is DC-coupled today).

---

<a id="chip-data"></a>

## Chip data

Supply data used for the power budget (main review [P2-10](hw_review_2026-11-06.md#p2-10)) and the regulators below. Datasheets: `Datasheets/adau1462-1466.pdf` (ADI, Rev. C), `Datasheets/C7397517.pdf` (XMOS XU316-1024-QF60B, 2021, preliminary) and `Datasheets/XU316-1024-xcore_ai-Datasheet_2_0_0.pdf` (XMOS, v2.0.0, 2025-01-13).

**ADAU1466** (fCORE = 294.912 MHz):
- Rails: IOVDD 1.71–3.63 V, AVDD and PVDD 2.97–3.63 V, DVDD 1.14–1.26 V (1.2 V core).
- **DVDD is made from IOVDD by an on-chip regulator with an external PNP** (NSS1C300ET4G recommended, up to 800 mA). So the core current is drawn **linearly from 3.3 V**, and the PNP dissipates (3.3 − 1.2) V × I_DVDD. Alternatively DVDD can be fed from an external 1.2 V supply (then VDRIVE → GND).
- DVDD current (Table 2, 25 °C / Table 3, −40…+105 °C): minimal program 213 / 213 mA, typical program 220 / **330 mA**, maximum program 233–495 / **485 typ, 920 mA max**. Idle/reset 18.7 mA typ (559 mA max hot).
- IOVDD **53 mA** at 3.3 V with all serial ports as clock masters; PVDD 10–15 mA; AVDD ≈ 2 mA.
- Sequencing: IOVDD first (or together), never AVDD/PVDD/DVDD before IOVDD. With the internal regulator this happens automatically.

**XU316-1024-QF60B** (2 tiles, 600 MHz):
- Rails: **VDD 0.9 V** (0.855–0.945 V, abs. max 1.05 V) and **PLL_AVDD 0.9 V** (ferrite + 1 µF filter); **VDDIOL/R/T 3.3 V**; **VDDIOB18 1.8 V** (bottom I/O domain is 1.8 V only) and OTP_VCC 1.8 V; USB_VDD33 3.3 V and USB_VDD18 1.8 V (can be left open if USB is unused). So the DSP board needs **0.9 V, 1.8 V and 3.3 V**.
- **I(VDD) active: 300 mA typ, 1000 mA max** (§14.6, at 0.9 V). PLL ≤ 5 mA. USB_VDD18 30–36 mA (HS), USB_VDD33 ≤ 25 mA. VDDIO up to 126 mA per domain (abs. max); realistically tens of mA.
- Sequencing: monotonic ramps, VDD and VDDIO within 50 ms of each other; VDDIOL/R/T valid before reset is released. Bulk ≥ 10 µF on VDD and VDDIO, ≥ 8 × 100 nF at VDD.

---

<a id="power-architecture"></a>

## Power architecture (A24, proposal 2026-11-25, input updated to 13.2 V on 2026-12-22)


**Input: +VIN 5–13.2 V on CN1.** In NeatAmp, CN1 is fed from the main board's **+13.2V** (U1 output, before L3) through main **CN6** (main review, [CN6](hw_review_2026-11-06.md#cn6)); standalone, the board runs from USB 5 V ([D8](#d8)). D3 (SS34) on CN1 drops ≈ 0.4 V, so the bucks see ≈ 12.8 V on NeatAmp. The board never uses the main board's +5V or 3.3V: CN2 pin 2 and CN3 pin 2 are unconnected (main A26). *History: first planned on main +5V (≈ 4.6 V) through U11 pin 2, then on 5V_PVDD (≈ 5.0 V, 2026-11-26), +13.2V since 2026-12-05 ([DSP README → input voltage](KiCADv10/DSP_Board/README.md#input-voltage-5132-v)).*

**Principle:** one buck per high-current rail, **each fed directly from +VIN_SYS (≈ 12.8 V on NeatAmp, ≈ 4.6 V standalone)**. Don't make 3.3 V first and then the cores linearly from it (that just moves the U4 problem onto the DSP board). Never connect two buck outputs to the same rail: these converters don't share current. Several bucks on the same *input* line is fine; give each its own 10 µF input cap.

**Reusing the AP632xx family (same as U4):** yes, it fits.
- VIN 3.8–32 V (UVLO rising 3.5 V), so both 13.2 V (minus D3) and USB 5 V (minus D2 and the load switch, ≈ 4.4–4.6 V) are fine. 2 A each, more than any single rail needs.
- **AP63203** (fixed 3.3 V, 1.1 MHz, LCSC C780769, already in the amp BOM) for 3.3 V.
- **AP63201** (adjustable, 500 kHz, **PWM only, no PFM**) for 1.2 V and 0.9 V. No light-load bursts in the audio band. The AP63200 (PFM version) is not recommended here.
- V_FB = 800 mV ±1 %, so 0.9 V and 1.2 V are both reachable. **Minimum on-time** is the limit at the high input: at 12.8 V and 500 kHz the 0.9 V buck needs ≈ 140 ns and the 1.2 V buck ≈ 190 ns, against t_ON(min) = 80 ns (1.7× margin on 0.9 V). The AP63203 (3.3 V, 1.1 MHz) needs ≈ 235 ns. At 4.6 V in they are all ≥ 0.39 µs.
- They have **no power-good pin**, but the EN pin has a precise threshold (1.18 V rising), which is enough for sequencing (below).

| Rail | Loads | Converter | Setting | Load (typ / max) |
|---|---|---|---|---|
| 3.3 V | ADAU1466 IOVDD (+ AVDD/PVDD via ferrite or small LDO); XU316 VDDIOL/R/T, USB_VDD33; QSPI flash, oscillator | **AP63203** | L 6.8 µH (EVM value), C_OUT ~~4 × 10 µF~~ **2 × 22 µF 1206** (2026-12-05) | ~0.3 A / ~0.35 A |
| 1.2 V | ADAU1466 DVDD (VDRIVE → GND, no PNP) | **AP63201** | ~~R1 30.9 k / R2 62 k~~ **49.9 k / 100 k** → 1.199 V (BOM values); L 6.8 µH; C_OUT ~~4 × 10 µF~~ **2 × 22 µF 0805** (2026-12-05) | 0.22–0.33 A / 0.49 A (0.92 A hot worst case) |
| 0.9 V | XU316 VDD | **AP63201** | ~~R1 7.68 k / R2 61.9 k~~ **12.4 k / 100 k** → 0.899 V (BOM values); L 6.8 µH; C_OUT ~~6 × 10 µF~~ **3 × 22 µF 0805** (2026-12-05) + ≥ 8 × 100 nF at the pins | 0.3 A / 1.0 A |
| 0.9 V PLL | XU316 PLL_AVDD | from 0.9 V via 600 Ω ferrite + 1 µF (XMOS) | | ≤ 5 mA |
| 1.8 V | XU316 VDDIOB18, OTP_VCC, USB_VDD18 | LDO from 3.3 V | | ~50 mA |

- **0.9 V accuracy:** XU316 VDD must stay within 0.855–0.945 V (±5 %), abs. max 1.05 V. Reference ±1 % plus 1 % resistors (the divider error counts only ~11 % at this ratio) gives about ±1.3 % DC, which leaves ~3.5 % for ripple and load steps. The core current steps by several hundred mA, so the output caps and the 500 kHz loop response matter: measure the dip on the first DSP board. If it's too large, add capacitance or use a faster (1–2 MHz) adjustable buck for this one rail.
- **Ripple:** ~~with 2.2 µH at 500 kHz, ΔI_L ≈ 0.66 A (0.9 V) and 0.81 A (1.2 V)~~. **Chosen 2026-12-02: 6.8 µH** (the part already in the BOM): ΔI_L ≈ 0.22 A (0.9 V) and 0.27 A (1.2 V) at 5 V in, and **≈ 0.25 / 0.32 A at 13.2 V in** (3.3 V: 0.15 → 0.33 A), ≈ 25–35 % of the real max load and far below the 4.5 A Isat. That means lower output ripple; the drop-in 4.7 µH SLO0630H4R7MTT is the fallback if the 0.9 V load step is slow (D7).
- **Input power and current:** ≈ 2.0 W typical, ≈ 3.3 W heavy, ≈ 3.9 W in the ADAU1466 hot worst case (~75–85 % efficiency; slightly lower from 13.2 V than from 5 V, ≈ +0.2 W). On NeatAmp (13.2 V): **≈ 0.15 A typical, ≈ 0.25 A heavy, ≈ 0.3 A worst case**, all from main U1. Standalone (≈ 4.6 V after the load switch and D2): ≈ 0.45 / 0.7–0.8 A, which is why USB-only use is limited to a 500 mA port budget with typical programs ([D8](#d8)).
- **Sequencing:**
  1. The AP63203 (3.3 V) starts first (EN tied to VIN, 4 ms soft-start).
  2. EN of both AP63201 bucks comes from the 3.3 V rail through a divider (e.g. 10 k / 10 k → 1.65 V, so they enable once 3.3 V passes ~2.4 V). That gives **IOVDD before DVDD** (ADAU1466) and **VDD within 50 ms of VDDIO** (XU316).
  3. The 1.8 V LDO follows 3.3 V directly.
  4. **XU316 RST_N and ADAU1466 RESET** stay low until all rails are up: a small voltage supervisor on 0.9 V/1.2 V, ANDed with DSP_RESET from the ESP32 (U10 pin 3). **XU316 side done 2026-11-30** ([D4](#d4)); ADAU1466 RESET still open ([D5](#d5)).
- **Input:** C58 47 µF bulk after D3, plus 10 µF + 100 nF at each buck's VIN. The bucks' 4 ms soft-start limits the inrush at power-up. The cables are only connected with the amp unpowered, so no hot-plug protection is designed in.
- **The amp board's 3.3V (CN7 pin 2)** is not used on this board: CN2 pin 2 is unconnected and the I²C pull-ups are on this board's own 3.3 V.

**DSP board input (was P2-10 finding 7):** the supply arrives through the CN6 → CN1 cable from main +13.2V. C58 and the buck input caps keep the DSP's load steps local, so U1 sees only a smoothed step of a few hundred mA at most (main [CN6](hw_review_2026-11-06.md#cn6) risk 1). At power-up the main U1 and this board's bucks both soft-start. Hot-plugging is excluded by procedure (cables only connected with the amp unpowered).

---

<a id="xu316-findings"></a>

## XU316 findings (datasheet v2.0.0, 2026-11-30)

### Datasheet schematic checklist (appendix H)

| Item | Requirement | Status |
|---|---|---|
| H.1 | VDD supply sized (300 mA typ, 1 A max) | U3 AP63201 2 A. Wiring open (D2) |
| H.1 | PLL_AVDD low-pass filtered | Open (D5): 600 Ω ferrite + 1 µF |
| H.1 | QF60B with 3.3 V VDDIO: supplies sequenced (don't turn VDDIOB18 on last) | +1V8 follows 3.3 V via U8; VDD last (EN from 3.3 V) ✅ |
| H.2 | Several decouplers per supply, ≥ 10 µF bulk per supply | +1V8 done (C8–C11). VDD, VDDIO open (D5) |
| H.3 | RST_N low until all VDDIO valid (multiple supplies) | U9 on `+0V9` ✅ (D4) |
| H.4 | Crystal per §7.3; 12 or 24 MHz for USB | Y1 24 MHz, Rd 680 Ω, Rf 1 MΩ, 22 pF ✅ |
| H.5 | QSPI flash on X0D01, X0D04–07, X0D10; flash supported by the tools | U7 ✅. Tool support of W25Q64JV: check with `xflash` on the first board |
| H.6 | xSYS2 decision; small 0.05" header | JTAG-only 2×5 1.27 mm ✅ (no xSCOPE link) |
| H.7 | X0D04–07 not pulled the wrong way at reset | No pull-ups on QSPI_D0–D3 ✅ |

### Decisions and reasoning

1. **Flash U7: W25Q64JVSSIQ, C83140.** Same part as C179171, which had only 6 in stock. 64 Mbit leaves room for a factory image plus a DFU upgrade image. SOIC-8 208 mil for hand rework. It runs from 3.3 V because the QSPI boot pins are in the 3.3 V VDDIOL/T domains (QF60B: left/right/top are 3.3 V only).
2. **No pull-ups on QSPI_D0–D3.** X0D04–X0D06 are sampled at reset with internal pull-downs as the boot mode (000 = QSPI flash). A habitual WP/HOLD pull-up on IO2 (X0D06) would select link boot. R1 (CS_N pull-up) follows datasheet Fig. 15.
3. **Crystal Y1: YXC X322524MOB4SI, C70590** (12 pF, ESR 50 Ω, ±10 ppm; 336k in stock). Within the datasheet's crystal spec (12 pF, ESR ≤ 60 Ω); network values from §7.3 for 12 pF crystals.
4. **JTAG CN5: JTAG-only xSYS2** (appendix G.3) on a 2×5 1.27 mm SMD header (C41376037). JTAG and RST_N are 1.8 V only, so pin 1 VREF = +1V8 and only a 1.8 V XTAG4 may be used. The header isn't shrouded or keyed.
5. **1.8 V LDO U8: TI TLV75518PDBVR, C2877863.** ~50 mA load (USB_VDD18 30–36 mA in HS + VDDIOB18). 1 µF in/out meets the TLV755P minimum (> 0.47 µF effective). C11 1 µF at USB_VDD18 per the datasheet's 1–10 µF.
6. **Reset supervisor U9: TI TPS3808G01QDBVRQ1, C130062.**
   - SENSE on `+0V9` via 10 k / 10 k: trip 0.405 V × 2 = **0.81 V** (−1.5 %/+1.5 % reference, 1 % resistors). Below the 0.855 V VDD minimum, so no false trips, and the 20 ms delay (CT open) covers U3's 4 ms soft-start.
   - `+0V9` is the last rail up, so watching it also covers 3.3 V and +1V8; the XU316's internal POR still watches VDD and VDDIOB18.
   - ~MR = DSP_RESET (internal 90 kΩ pull-up to 3.3 V): the ESP32 resets the XU316 together with the ADAU1466.
   - Open-drain output, R4 10 kΩ to +1V8 (RST_N is a 1.8 V pin). The XTAG4 can pull it low too.
   - TI's TPS3808G01DBVR (C19653) has 1 in stock; C42394092 is a TECH PUBLIC clone; the WSON TPS3808G01DRVR (C477447) has a **different pinout** (pin 1 VDD … pin 6 RESET). Hence the Q1 automotive SOT-23-6 (86 in stock).
