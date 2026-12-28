# KiCad 10 + FreeRouting + JLCPCB Project Guidelines

## Environment & Tooling
- **OS:** macOS
- **Editor:** Visual Studio Code with Claude Code
- **EDA:** KiCad 10
  - `kicad-cli` path: `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`
  - If running `kicad-cli` directly fails, prepend `/Applications/KiCad/KiCad.app/Contents/MacOS` to `PATH` or call the full binary path.
- **Auto-Router:** FreeRouting (Specctra `.dsn` / `.ses` workflow via KiCad Plugin or CLI)
- **kicad-tools:** `kct` (kicad-tools 0.30.0, `/Users/iko/.local/bin/kct`). See [kicad-tools (kct)](#kicad-tools-kct) below.
- **Fab & Assembly House:** JLCPCB (Standard PCB manufacturing + SMT PCBA assembly)

---

## Core Architectural Rules (Strict)
1. **DO NOT manually edit copper geometry in `.kicad_pcb`:**
   - Never write or modify `(segment ...)`, `(arc ...)`, `(via ...)`, or `(zone ...)` S-expression coordinates directly unless explicitly instructed for a simple bulk property update (e.g., changing net width).
   - Trace routing is handled manually in KiCad (critical nets) and via **FreeRouting** (general signals).
2. **Use `kicad-cli` as the source of truth:**
   - Never guess whether a board passes ERC or DRC. Always run `kicad-cli` and parse the JSON/text output.
   - Always close the KiCad PCB/Schematic editor or remind the user to save (`Cmd+S`) before running `kicad-cli` or importing `.ses` files so file locks and unsaved state do not conflict.
3. **Always back up before modifying project files:**
   - Before running any script that modifies `.kicad_sch`, `.kicad_pcb`, or `.kicad_pro`, ensure git status is clean or copy the target file to `.bak/`.

---

## JLCPCB Design & Assembly Constraints
When configuring `.kicad_pro` design rules, auditing schematics, or reviewing DRC reports, enforce **JLCPCB Standard Capabilities**:

### PCB Fabrication Rules: the two boards in this project
Both are 4-layer JLCPCB boards on a 7628 stack-up, but the copper weight differs. JLC's limits depend
on it, so **never apply one board's numbers to the other**. JLC limits below are from the
[capabilities page](https://jlcpcb.com/capabilities/pcb-capabilities), read 2026-11-22; re-check them
before ordering.

#### Main amp board: `NeatAmp.kicad_pcb` (+ `NeatAmp.kicad_dru`)
- **Stack-up:** JLC041621-7628, 1.6 mm. **2 oz (0.07 mm) outer, 1 oz (0.035 mm) inner.** (Changed from JLC04162H-7628 = 0.5 oz inner on 2026-12-28.)
  - F.Cu: signals and power.
  - In1.Cu: solid GND plane, with an AGND island under the TAS3251 analog side.
  - In2.Cu: PVDD planes, 3V3 lanes (`3V3_LANE_*`) and GND pours.
  - B.Cu: signals and power pours.
  - Keep signals off In1/In2.
- **JLC limits for 2 oz outer copper:**
  - min track / spacing: 0.16 / 0.16 mm
  - PTH and via annular ring: ≥ 0.254 mm
  - SMD pad to pad, different nets: 0.15 mm
  - via hole / NPTH to track: 0.2 mm; PTH to track: 0.28 mm; inner-layer PTH hole to copper: 0.3 mm
  - copper to routed edge: ≥ 0.2 mm (V-cut 0.4 mm)
  - solder-mask bridge only between pads ≥ 0.20 mm apart
  - silkscreen line ≥ 0.15 mm, text ≥ 1.0 mm
- **Project rules (`NeatAmp.kicad_pro`):**
  - min track 0.16, min clearance 0.16, min annular 0.254, min via 0.80, min through-hole 0.30
  - hole clearance 0.20, hole to hole 0.25, copper to edge 0.30
- **Net classes:**

  | Class | Track | Clearance | Via |
  |---|---|---|---|
  | Default | 0.25 | 0.20 | 0.82/0.30 (signal via) |
  | Audio_Diff | 0.25 | 0.20 | 0.82/0.30 |
  | Power | 1.016 | 0.25 | 1.016/0.508 (power via) |
  | Speaker | 1.778 | 0.25 | 1.016/0.508 |

  - Via presets: 0.82/0.30 and 1.016/0.508.
    - Big via (1.016/0.508) wherever it fits: PVDD, 12V_GVDD, VBUS1, the 3.3V supply path (caps, IC supply pins), speaker nets, and GND vias that return current at power parts (PVDD caps, U12, regulators, CN6).
    - Small via (0.82/0.30): signals, 3.3V pull-up taps, AGND, GND stitching and logic-decoupling GND. Vias inside pads (U2 thermal pad, C105/C108/C109) stay as they are.
    - Applied 2026-12-20: 82 vias upsized. 17 stayed small for lack of space (tight PVDD/GND pairs at C75/C76/C84/C86, U12 pins 9/10/30, U4 GND, C6, TP1, D4/C107).
  - **0.82 mm is the smallest pad that meets the 0.254 annular ring with a 0.30 drill.**
- **`NeatAmp.kicad_dru` custom rules:**
  - pad-to-pad 0.16 mm (fine-pitch U12 HSSOP-56, U1/U3 LMQ66430)
  - PTH hole to copper 0.30 mm
  - 0.16 mm inside the U1/U3 courtyards and against CN14 (USB-C) pads
- **Order options:** TG155, ENIG, plugged vias, flying-probe test, "remove mark", IPC Class 2.
  - PCBA Standard, **top side only**: bottom parts C20, C68, C80, C81, C108, C109 are hand-fitted and excluded from the CPL.
- **Accepted DRC errors:** 12 errors (L7/L8 … L13/L14 alternative-inductor courtyard overlaps and PTHs in courtyards) are excluded in `.kicad_pro`.
  - Compare DRC counts with the last commit instead of expecting 0.
  - About 160 silk/library warnings are pre-existing.

#### DSP board: `DSP_Board/NeatAmp_DSP.kicad_pcb` (+ `NeatAmp_DSP.kicad_dru`)
- **Stack-up:** JLC04161H-7628, 1.6 mm. **1 oz (0.035 mm) outer, 0.5 oz inner.**
  - All tracks on F.Cu/B.Cu; In1/In2 carry only planes.
  - 0402 passives stay on the top side (too small to hand-solder).
- **JLC limits for 1 oz outer, 4-layer:**
  - min track / spacing: 0.09 / 0.09 mm
  - min via: 0.2 mm drill (0.45 mm pad is the smallest preset used here)
  - copper to edge ≥ 0.2 mm
  - silkscreen line ≥ 0.15 mm, text ≥ 1.0 mm
- **Project rules (`NeatAmp_DSP.kicad_pro`):**
  - min track 0.10, min clearance 0.10, min annular 0.10, min via 0.45, min through-hole 0.25
  - hole clearance 0.20, hole to hole 0.25, copper to edge 0.30
  - `NeatAmp_DSP.kicad_dru`: 0.10 mm clearance for the XU316 JTAG/xLink nets and the static GPIOs `XU_PRESET0/1`, `VBUS_DET` only (U5 fan-out vias).
- **Net classes:**

  | Class | Track | Clearance | Via |
  |---|---|---|---|
  | Default | 0.20 | 0.15 | 0.6/0.3 |
  | Power | 0.40 | 0.15 | 0.6/0.3 |
  | PowerIn | 1.0 | 0.15 | 0.8/0.4 |
  | SPDIF | 0.50 | 0.15 | 0.6/0.3 |
  | USB | 0.254 (diff pair 0.254/0.2) | 0.15 | 0.6/0.3 |

  - Via presets: 0.45/0.25 (fine pitch around ADAU1466/XU316), 0.6/0.3 and 0.8/0.4.
  - Check USB against JLC's impedance calculator (JLC04161H-7628, 90 Ω) if the runs get long.
- **Board size:** JLC Standard PCBA needs the board ≥ 70 × 70 mm; the outline is sized for that.
- **Mechanics:** it stacks on the main board (standoffs at main MH2/MH5/MH6/MH7). Check both boards when moving holes or connectors.
- Details: `DSP_Board/README.md` (Board, GND pours) and `../hw_review_DSP_board.md`.

#### Both boards
- Silkscreen: no silkscreen over exposed pads.
- Rule 2 below applies: confirm any rule change with `kicad-cli pcb drc`.

### JLCPCB PCBA (SMT Assembly) Rules
- **Part Selection:** Prioritize **JLCPCB Basic Parts** over Extended Parts to minimize setup fees.
- **Required Symbol/Footprint Fields:** Every component intended for SMT assembly must have valid `LCSC` (e.g., `C123456`), `Manufacturer`, and `MPN` fields in the schematic so BOM/CPL exports match JLCPCB's parts library.
- **Component Spacing & Orientation:**
  - Keep passives (`0402`, `0603`, `0805`) spaced `>= 0.25 mm` courtyard-to-courtyard.
  - Ensure Pin 1 / polarity markers (diodes, LEDs, polarized caps, ICs) are clearly visible on `F.SilkS` and match JLCPCB's rotation convention during CPL export.
  - Avoid placing tall or bottom-side SMT parts unless double-sided assembly is explicitly planned.

---

## Standard Workflows

### 1. ERC & DRC Verification Gate
Whenever asked to verify the schematic or board, execute:
```bash
# Schematic ERC
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli sch erc \
  --format json \
  --exit-code-violations \
  *.kicad_sch

# PCB DRC (refills zones and verifies schematic parity)
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli pcb drc \
  --format json \
  --schematic-parity \
  --refill-zones \
  --exit-code-violations \
  *.kicad_pcb
```
- Summarize violations grouped by severity (`error` vs `warning`), exact coordinates `(x, y)`, and affected nets/footprints.
- Second engine: `kct net-status <pcb> --format json` must show 0 incomplete nets.
  - `kct check <pcb> --mfr jlcpcb --layers 4 --copper 2` (main) or `--copper 1` (DSP), compared against the kct baseline below.
  - kct `check` locations are sheet-absolute; `net-status`/`board-view` positions are board-relative.

### 2. FreeRouting Workflow Assistance
- **Pre-routing check:** Verify that `Edge.Cuts` forms a single closed polygon, net classes in `.kicad_pro` match JLCPCB clearances, and critical nets (power, GND, crystals, USB/differential pairs) are pre-routed and locked (`locked`) in `.kicad_pcb`.
- **Post-routing audit:** After the user imports the FreeRouting `.ses` file and saves `.kicad_pcb`, immediately run the DRC verification gate above, check for unrouted nets (`unconnected`), and inspect via counts/thermal reliefs.
- **Known plugin pitfalls (main board):**
  - The plugin's SES import replaces **all** tracks and vias.
  - The DSN has no zone fills, so Freerouting also re-routes GND and the power nets.
  - On import, every via gets its netclass drill: 0.82/0.30 GND vias became 0.82/0.508, failing the 0.254 annular ring.
  - It may route signals on In1 (the GND plane) and cut it.
  - After a plugin run, diff via sizes and In1 segments against the last commit.
- **Preferred: `tools/freeroute_nets.py`** (KiCad's bundled python3, board closed):
  - routes only the named nets, with In1/In2 as planes and existing copper fixed;
  - imports only the new tracks, with the netclass via (signal 0.82/0.30);
  - then run DRC with `--refill-zones`.
  - Options `--width/--clearance/--via D:H` set the routed class; the defaults are the main board's signal class.
    - DSP board: `--width 0.2 --clearance 0.15 --via 0.6:0.3`.
  - On the dense DSP board it failed (26 min, XU316 nets unrouted, 113 mm detours).
- **Dense areas: `tools/grid_route.py`**, a 2-layer A* grid router (KiCad's python3, board closed):
  - adds tracks only for the named nets; existing copper and buck GND pours are obstacles;
  - `--block x1,y1,x2,y2[,F|B|V]` keeps routes out of an area (`V`: vias only, e.g. under a QFN body). On the DSP board, always block the USB isolation gap: `--block 61,72.7,81.85,94.3 --block 81.5,78.9,83.45,89.5`;
  - `--orders N` tries other net orders and keeps the one that completes the most nets;
  - `--dump map.png [--dump-window ... --dump-scale N]` draws the free-space map;
  - `GR_FLOOD=1` prints how far each copper island can reach, which shows pins that are walled in by their own decoupling;
  - check every run with `kicad-cli pcb drc --refill-zones`, and diff via nets: a track that touches a via of another net can silently re-net it when the board is saved.

### kicad-tools (kct)
`kct` is a headless KiCad toolkit and a second DRC engine next to `kicad-cli`.
- Start with `kct agent-guide` and `kct <command> --help`.
- With `--format json` it writes one JSON document to stdout; parse that, not the text output.
- Run it on a scratch copy first when unsure whether a command writes.

**Read-only commands that work on the main board:**
- `kct net-status NeatAmp.kicad_pcb --format json`: routing completeness. Baseline 2026-12-19: 165/165 nets complete.
- `kct check NeatAmp.kicad_pcb --mfr jlcpcb --layers 4 --copper 2 --format json`: pure-Python DRC with JLC DFM checks. It takes a few minutes and exits 2 while errors remain.
  - **Baseline 2026-12-19, after the via-in-pad fix: 787 errors, 527 warnings.**
  - About 670 of the errors are silkscreen (line width, silk to pad, silk over copper), mostly from library footprints.
  - Copper and DFM items still to triage:

    | Check | Errors |
    |---|---|
    | `tht_smd_spacing` | 23 |
    | `min_pad_size` | 12 |
    | `via_in_pad` (intentional: U2-21 thermal vias, GND vias in C68/C105/C108/C109 pads) | 8 |
    | `edge_clearance_pad_hole` | 5 |
    | `dimension_plated_slot_length` | 4 |
    | `courtyards_overlap` (the accepted L7..L14) | 4 |

  - Compare against this baseline; don't expect 0.
- `kct mfr rules jlcpcb --layers 4 --copper 2` and `kct mfr info jlcpcb` show kct's fab profile.
- `kct board-view list <pcb>` works now. The image views (`net`, `overview`, `crop`) need `pip install 'kicad-tools[visualization]'` (matplotlib), which is not installed yet.

**Caution: kct's built-in JLC profiles are looser than this project's rules.**
- kct's 4-layer 2 oz profile: 0.15 mm track/space, 0.10 mm annular ring, 0.2/0.45 mm via.
- Our main board: 0.16 mm track/space, 0.254 mm annular ring, 0.30 drill / 0.82 pad. See the JLC section above.
- **Never run `kct mfr apply-rules`, `kct fix-*`, `kct repair-*`, `kct route*`, `kct optimize-*` or `kct zones`/`stitch` on the main board without asking.** They rewrite rules or copper.
- `kicad-cli` DRC with the project rules stays the gate. `kct check` is a second opinion; it catches DFM issues `kicad-cli` doesn't, such as acid traps, slivers and THT-to-SMD spacing.

### Scripted pours (main board)
Pours are created by re-runnable scripts in `tools/` (shared `pourlib.py`). Each script replaces its zones by name, so edit the script and re-run it rather than editing the zones by hand:
- `lc_filter_pours.py`
- `bulk_cap_pours.py`
- `cn1_gnd_pours.py`
- `in2_gnd_pour.py` (`GND_LEFT_IN2`, the In2 reference for B.Cu signals on the digital side)
- `out_lane_pours.py` (outlines of `OUTA+_POUR` / `OUTB-_POUR`, 3.4 mm lanes; OUTB- mirrors OUTA+)

Check for `~NeatAmp.kicad_pcb.lck` before every write; KiCad is often open.

### 3. JLCPCB Manufacturing & Assembly Export
When asked to prepare fabrication/assembly files, generate outputs into `./jlcpcb_export/`:
- **Gerbers + Drill files:** Export via `kicad-cli pcb export gerbers` and `kicad-cli pcb export drill` (Excellon format, millimeters, PTH and NPTH merged or clearly separated per JLCPCB specs) and zip them.
- **BOM & CPL (Pick-and-Place):** Generate CSV files containing `Comment`, `Designator`, `Footprint`, `LCSC Part #` (BOM) and `Designator`, `Mid X`, `Mid Y`, `Layer`, `Rotation` (CPL), and verify no assembled parts are missing an `LCSC` number.
