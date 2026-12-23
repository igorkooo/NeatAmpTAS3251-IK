# U1 and U3 Thermal Via, JLCPCB DFM, and Supply Routing Review

Project: `KiCADv10/NeatAmp.kicad_pcb` (read-only review; no design files modified)

## 1. Extracted Board Facts

| Parameter | U1 (13.2 V buck) | U3 (5 V buck) |
|---|---|---|
| Part / Package | `LMQ66430MC3RXBRQ1`, VQFN-14 (`2.6 × 2.6 mm`, 0.5 mm pitch) | `LMQ66430MC3RXBRQ1`, VQFN-14 (`2.6 × 2.6 mm`, 0.5 mm pitch) |
| Center / Position | `(111.750, 122.452)` mm, `F.Cu`, rot 0° | `(127.918, 33.566)` mm, `F.Cu`, rot 0° |
| Exposed GND Pad (Pad 15) | `1.0 × 1.0 mm`, net `GND` | `1.0 × 1.0 mm`, net `GND` |
| Thermal Via Inside Pad 15 | **1×** (`0.82 mm` pad / `0.30 mm` drill, `F.Cu`–`B.Cu`, `GND`) | **1×** (`0.82 mm` pad / `0.30 mm` drill, `F.Cu`–`B.Cu`, `GND`) |
| Via Annular Ring | `0.26 mm` | `0.26 mm` |
| Via-to-Pad-15 Edge Margin | `0.09 mm` per side | `0.09 mm` per side |
| Pad-15-to-Outer-Pad Gap | `0.30 mm` | `0.30 mm` |
| Nearby Perimeter GND Vias | 6× (`0.82 / 0.30 mm`) at 2.22–3.21 mm from center | 7× (`0.82 / 0.30 mm`) at 2.35–3.31 mm from center |
| Board Tenting Setting | `(tenting (front yes) (back yes))`, `(pad_to_mask_clearance 0)` | Same |
| Stackup Copper Weights | `F.Cu` = `0.07 mm` (**2 oz**), `In1.Cu` = `0.0152 mm` (~0.5 oz), `In2.Cu` = `0.0152 mm` (~0.5 oz), `B.Cu` = `0.07 mm` (**2 oz**) | Same |
| Prepreg / Core Thickness | `F.Cu`–`In1.Cu`: `0.2104 mm` (7628, Er=4.4); `In1.Cu`–`In2.Cu`: `1.065 mm` (FR4 core); `In2.Cu`–`B.Cu`: `0.2104 mm` | Same |

## 2. JLCPCB Via-in-Pad DFM & Assembly Impact

**Finding: Yes — an open 0.30 mm via directly inside exposed pad 15 will cause reflow issues if ordered as a standard (non-POFV) PCB.**

- Although the board file sets `(tenting (front yes) (back yes))`, pad 15 is an SMD solder land with an **open `F.Mask` aperture**. Front-side tenting does **not** cover a via inside an open SMD pad.
- During reflow, an unfilled hole directly in the solder land causes **solder wicking**, **voiding/outgassing**, **solder starvation** (reduced thermal contact area), and potential **part float/tilt** on a `2.6 × 2.6 mm` VQFN.
- Geometrically, the `0.82 mm` pad / `0.30 mm` drill / `0.26 mm` annular ring passes JLCPCB standard 4-layer fabrication rules easily.

| Option | JLCPCB Order Setting | Solder Wicking Risk | Cost Impact | Recommendation |
|---|---|---|---|---|
| **A. Keep via-in-pad (best)** | **Epoxy-filled & copper-capped (POFV)**, 4-layer | None (flat, solderable surface) | Extra surcharge on 4-layer (standard/free only on 6L+) | Best electrical & thermal option |
| **B. Standard PCB (lowest cost)** | Remove via from pad 15; add **tented** perimeter GND vias outside the pad/body tied to solid 2 oz `F.Cu` GND pour | None | Zero extra cost | Good if power dissipation stays modest |
| **C. Open/tented via inside pad 15** | Default standard process | **High** | Zero extra cost | **Avoid** for SMT assembly |

**Stencil note:** Use a segmented (window-pane) paste aperture on pad 15 if keeping POFV to limit voiding and excess solder volume. Confirm JLCPCB's exact 4-layer POFV surcharge and drill table in their order calculator before release (typically 0.15–0.50 mm supported for filled-and-capped vias).

## 3. Thermal Via Sufficiency

Calculated via-barrel thermal resistance using conservative electroplated copper conductivity `k = 350 W/(m·K)` and `25 µm` nominal plating (`20 µm` IPC-6012 Class 2 min shown in parentheses):

| Configuration | `R_th` (`F.Cu` → `In1.Cu`, 0.218 mm) | `R_th` (`F.Cu` → `B.Cu`, 1.516 mm) | Fit Inside `1.0 × 1.0 mm` Pad 15 |
|---|---:|---:|---|
| **1× 0.30 mm drill (current)** | **24.4 °C/W** (31.0 °C/W at 20 µm) | **169.7 °C/W** (215.5 °C/W) | Yes (`0.82 mm` pad, `0.09 mm` edge margin) |
| 4× 0.20 mm drill (2×2 @ 0.50 mm pitch) | 8.8 °C/W | 61.3 °C/W | Very tight (~0.025 mm margin with `0.45 mm` pad) |
| **4× 0.15 mm drill (2×2 @ 0.50 mm pitch)** | **11.3 °C/W** | **78.8 °C/W** | Yes (~0.075 mm margin with `0.35 mm` pad) |

**Reference TI LMQ66430 datasheet thermal metrics (RXB VQFN-14):**
- `R_θJA` (standard JEDEC): `66.1 °C/W`
- `R_θJA` (LMQ66430-2EVM): `45 °C/W`
- `R_θJB`: `26.2 °C/W`, `R_θJC(top)`: `53.6 °C/W`

**Assessment:**
- Because `In1.Cu` is only `0.2104 mm` below `F.Cu`, a single `0.30 mm` via gives a usable path (`~24–31 °C/W`) to the continuous internal GND plane, and the 2 oz `F.Cu` copper spreads heat laterally into the GND pour and nearby perimeter vias.
- At light-to-moderate losses (`< 0.5 W` per converter), 1× `0.30 mm` via adds `< ~12–15 °C` across the via barrel and is generally survivable.
- However, it is **thin on thermal margin** for sustained higher-current operation (`0.5–1.0 W` losses). If you pay for JLCPCB POFV anyway, upgrading pad 15 to a **2×2 array of `0.15 mm` drill** vias (at `0.50 mm` pitch, `0.35 mm` pad) cuts the via thermal resistance by **more than half** (`24.4 → 11.3 °C/W` to `In1.Cu`) with minimal extra layout effort.
- If you drop POFV to save cost, pull the via out of pad 15 and cluster **4–6 tented `0.30 mm` vias** immediately around the GND pin / package perimeter tied directly to a solid (non-thermal-relief) 2 oz `F.Cu` GND pour.

## 4. Supply Routing: Top Layer Only vs Inner-Layer Supply Flood

### Actual Routing on `NeatAmp.kicad_pcb`

U1 and U3 are **not** solely fed on `F.Cu`:

| Path | Layer(s) | Trace Width & Copper | Approx. Length | Est. DC Resistance | Voltage Drop @ 1 A / 2 A |
|---|---|---|---:|---:|---:|
| `PVDDLMQ`: `R4` → `U1` | `F.Cu` + local `PVDDLMQ` pour (`C6, C7, C2, C3`) | `1.016 mm` (40 mil), **2 oz** | ~22 mm | `~5.3 mΩ` | `5.3 mV / 10.6 mV` |
| `PVDDLMQ`: `R4` → `U3` | `F.Cu` → **`B.Cu`** → 2× vias (`1.016 / 0.508 mm`) → `F.Cu` pour (`C24–C28`) | `1.016 mm` (40 mil), **2 oz** | ~118 mm (103 mm on `B.Cu`) | `~28.5 mΩ` (incl. `~1.25 mΩ` for 2 vias) | `28.5 mV / 57.1 mV` |

### Inner-Layer Zone Recommendation

- **Keep `In1.Cu` as solid `GND` — do NOT replace it with a supply flood.**
  - `In1.Cu` sits only `0.21 mm` below `F.Cu`. It provides the low-inductance high-frequency return path directly under U1, U3, and their input capacitors (`C2/C3/C6/C7`, `C25–C28`), acts as the primary heat spreader from pad 15, and maintains a continuous reference plane for signals.
- **Do NOT add a full-board `PVDDLMQ` flood on `In2.Cu`.**
  - `In2.Cu` already carries `PVDD` (speaker amp supply), `3.3V` corridors, and `GND`.
  - With **2 oz outer copper**, local `F.Cu` `PVDDLMQ` pours right at each buck IC, and 4× `2.2 µF` + `47 µF` input decoupling at each converter, the current path is already low-impedance and low-loss (`< 60 mV` DC drop even at 2 A on the longer `U3` branch).
- **Check U1 pin 3 neck:** Two short `0.254 mm` segments (`2.75 mm` combined) connect `U1` pin 3 (`PVDDLMQ`) to the `1.016 mm` feed. Ensure the `F.Cu` `PVDDLMQ` zone pour fully encompasses these segments (and refill zones before fab) so the connection is not bottlenecked to `0.254 mm`.

## 5. Summary of Actions

1. **JLCPCB DFM:** Either enable **epoxy-filled & copper-capped (POFV)** for 4-layer fabrication (recommended), or remove the via inside pad 15 and rely on **tented** perimeter GND vias.
2. **Thermal margin:** If selecting POFV, upgrade each pad 15 from `1× 0.30 mm` to `2×2 0.15 mm` (`0.35 mm` pad, `0.50 mm` pitch) to more than halve via thermal resistance to `In1.Cu`.
3. **Planes:** Leave `In1.Cu` as continuous `GND` and keep `In2.Cu` as currently allocated; outer 2 oz copper + local `PVDDLMQ` pours are sufficient for U1 and U3.
4. **Verify pour:** Confirm U1 pin 3's `0.254 mm` `PVDDLMQ` segments are submerged in the filled `F.Cu` `PVDDLMQ` zone.
