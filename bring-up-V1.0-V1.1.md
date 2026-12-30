# Initial power-on test plan (V1.0/V1.1 boards)

Step-by-step first power-up: rails without firmware, then flashing, then firmware with the power stage
locked off, and only then the amplifier itself. **Do not go to the next stage until the current one passes.**

Pin and part names are the V1.0/V1.1 silkscreen names. Nothing here has been run on a board yet: values
marked *(est.)* are estimates, the rest come from the netlist and datasheets.

## Short answers

| Question | Answer |
|---|---|
| When do I solder the output inductors (L7–L14)? | **After stage 4, before stage 5** (the first time the power stage is switched on). Rails, flashing and I²C don't need them. Without them CN2/CN3 are not connected to U12 at all, so a speaker stays silent. Never bridge them with wire |
| When may I connect speakers? | **Stage 7**, after the DC check (stage 5) and the dummy-load test (stage 6) |
| How far can I go with no cooling? | **Through stage 4, with no time limit.** RESET_AMP is held low there and U12 dissipates only ≈ 0.25 W |
| When do I need the temporary heatsink? | **From stage 5**, as soon as U12 switches, even without audio |
| When do I need the final heatsink? | Before long listening, high power or 35 V (stage 8) |

## Stages

| Stage | Supply | Firmware | RESET_AMP | Inductors | Cooling U12 |
|---|---|---|---|---|---|
| [0. Unpowered checks](#stage-0-unpowered-checks) | none | none | – | no | none |
| [1. Digital rails](#stage-1-digital-rails-from-5-v) | 5 V on H2 | none | held low | no | none |
| [2. Bucks and LDOs](#stage-2-bucks-and-ldos-from-pvdd) | PVDD 20 V, then 24 V | none | held low | no | none |
| [3. Flash the ESP32](#stage-3-flash-the-esp32) | 5 V on H2 | first flash | held low | no | none |
| [4. Turn-on logic](#stage-4-turn-on-logic-power-stage-locked-off) | PVDD 20–24 V | yes | **held low by wire** | no | none |
| [5. Power stage, no load](#stage-5-power-stage-on-no-load) | PVDD 20–24 V | yes | released | **fitted** | temporary |
| [6. Dummy load](#stage-6-audio-into-a-dummy-load) | PVDD 20–24 V | yes | released | fitted | temporary |
| [7. Speakers](#stage-7-speakers) | PVDD 20–24 V | yes | released | fitted | temporary |
| [8. Full PVDD](#stage-8-full-pvdd-35-v) | 35 V | yes | released | fitted | **final** |

## Rules for every stage

- **Tools:** current-limited bench supply (≥ 24 V), multimeter, 3.3 V UART adapter; from stage 5 also a scope and
  an 8 Ω power resistor.
- **Never use the 5 V supply on H2 and PVDD at the same time.** Disconnect one before connecting the other.
- **Check CN1 polarity with a meter before every connection:** pin 1 = +, pin 2 = GND. Q1 does not block a
  reversed supply.
- **Discharge before touching:** PVDD has 6600 µF. After switching off, wait until TP1 < 2 V, or discharge it with
  about 1 kΩ / 2 W. Never short it.
- Change shunts, wires and parts only with the power off and TP1 < 2 V.
- **Stop and switch off** if the supply goes into current limit for more than a second or two, a rail is outside
  its range, or any part is too hot to touch.

## Why RESET_AMP must be held low without firmware

On V1.0/V1.1, R45 pulls RESET_AMP **up** and R7 pulls ENABLE_12V **up**. With PVDD connected and no firmware,
GVDD turns on and U12 **starts switching by itself**, with no cooling and no configuration. Removing the U14/U15
shunts doesn't prevent this. Use one of these:

- **Recommended:** do [change 8](README-V1.0-V1.2.md#recommended-makes-the-board-behave-like-v13) (pull-downs,
  [step P1](tas/README.md#optional-pop-free-rework-v13-equivalent)) before stage 1. It is required before stage 5 anyway.
- **Temporary:** two wires, **U14-6 → GND** (RESET_AMP) and **U15-8 → GND** (ENABLE_12V). U15-1 is GND.
  With these wires in place, the U14 5-6 and U15 7-8 shunts must be **off**.

---

## Stage 0: unpowered checks

- [ ] Changes [1–5](README-V1.0-V1.2.md#must-do-before-the-first-power-up) done (steps A1–A7 and A9). D5 and D3 polarity checked.
- [ ] RESET_AMP and ENABLE_12V pulled low by one of the two methods above.
- [ ] Shunts: **U13 3-4 on** (600 kHz). **All U14, U15 and H2 shunts off.** Never U15 1-2 or H2 1-2.
- [ ] No inductors, no speakers, nothing on U7, U10, U11.
- [ ] No short to GND on TP1 (PVDD), TP2 (+13.2V), TP3 (12V_GVDD), TP4 (+5V), TP5 (3.3V), TP7 (+3.3VA). The reading
  should rise as the capacitors charge from the meter, not stay near 0 Ω.
- [ ] U14-6 and U15-8 to GND: ≈ 0 Ω with the wires. With change 8: U14-6 ≈ 10 kΩ, U15-8 ≈ 4.7 kΩ (roughly;
  other parts on the net can lower it).

## Stage 1: digital rails from 5 V

Supply: 5.0 V, **limit 300 mA**, + to H2-1, − to H2-15. PVDD not connected. No firmware is needed: a blank ESP32
only restarts in its boot loader.

| Measure | Expected | If not |
|---|---|---|
| Supply current | < 150 mA *(est.)* | At the limit: short on +5V or 3.3V |
| TP4 (+5V) | 5.0 V | |
| TP5 (3.3V, U4) | 3.2–3.4 V | Check U4, L5 |
| TP7 (+3.3VA, U5) | 3.2–3.4 V. R10 enables it, no firmware needed | Check U5, R10 |
| TP9 (EN) | ≈ 3.3 V | Change 2 (EN pull-up) missing |
| U14-6 and U15-8 | < 0.4 V | Fix this before stage 2 |
| TP27 (U3 output side of D5) | Well below 5 V | ≈ 5 V: D5 is reversed or shorted |

- [ ] All values OK after 5 minutes, U4 not hot. Then disconnect the 5 V supply.

## Stage 2: bucks and LDOs from PVDD

Supply: **20 V, limit 300 mA**, on CN1. Connect with the output off, then switch it on. It charges 6600 µF first, so
expect about half a second in current limit. If it hangs in the limit at a few volts, switch off and
retry once with 500 mA before looking for a short.

**2a. With ENABLE_12V low:**

| Measure | Expected | If not |
|---|---|---|
| Supply current after charging | < 100 mA *(est.)* | Switch off, look for a hot part |
| TP1 (PVDD) | Within ≈ 0.1 V of the supply | 0.7–1.4 V lower: Q1 isn't on (D1, R2, R5) |
| TP30 (PVDDLMQ) | ≈ TP1 | R4, L1 |
| TP2 (+13.2V, U1) | 13.2 V ±2 % (12.9–13.5 V) | Is C1 removed? |
| U15-6 (GOOD_13.2V) | ≈ 3.3 V | U1 not in regulation |
| TP27 (U3 output) | 4.9–5.15 V | Check U3 |
| TP4 (+5V, after D5) | ≈ 4.5–4.8 V. **This is normal**, D5 drops ~0.4 V | ≈ 0 V: D5 reversed |
| TP5 (3.3V) and TP7 (+3.3VA) | 3.2–3.4 V | |
| TP3 (12V_GVDD, U2) | ≈ 0 V | U15-8 isn't low |
| TP29 (RESET_AMP) | < 0.4 V | **Switch off.** U12 may be switching |

**2b. 12 V LDO (U2).** RESET_AMP stays low. Do this only if TP2 was 13.2 V in 2a.

1. Switch off and wait for TP1 < 2 V.
2. Enable U2 by hand:
   - with the temporary wires: remove **only** the U15-8 wire (R7 then pulls it up);
   - with change 8: fit **1 kΩ from U15-2 (3.3 V) to U15-8** (gives about 2.7 V; U2 needs ≥ 2.0 V).
3. Switch on and measure:

| Measure | Expected |
|---|---|
| TP3 (12V_GVDD) | 12.0 V (11.7–12.3 V) |
| TP23 (U12 DVDD) | 3.0–3.6 V |
| TP25 (U12 AVDD) | ≈ 7.8 V |
| TP29 (RESET_AMP) | Still < 0.4 V |
| TP20, TP22, TP24, TP26 (U12 outputs) | No 600 kHz switching (scope), near 0 V |

4. Switch off, wait, then undo step 2 (refit the wire or remove the 1 kΩ).

**2c.** Repeat 2a at **24 V** and leave it on for 15 minutes.

- [ ] All rails stable; U1, U3, U4 and D5 only warm. Optional: scope SW of U1 and U3
  ([test 2](README-V1.0-V1.2.md#a-before-ordering-v13-results-change-the-v13-design)).

## Stage 3: flash the ESP32

Follow [section C](tas/README.md#c-flash-the-firmware-first-without-pvdd) of the firmware README: 5 V on H2-1, UART on
H2-3/H2-5 (V1.1: USB-C). PVDD off.

- Shunts: fit U15 3-4, U15 5-6 and H2 13-14. **Keep U15 7-8 and U14 5-6 off**, and keep RESET_AMP and ENABLE_12V low.
- Flash something harmless first, such as ESP-IDF `hello_world` built for Octal PSRAM. It proves the UART, flash and
  boot without driving any pins.
- Then run an **I²C scan** (SDA IO0, SCL IO45). U12's control part runs from 3.3 V, so it answers without PVDD.

- [ ] Log shows a normal boot and 8 MB PSRAM, with no restart loop.
- [ ] I²C scan finds U12 at **0x4A** (7-bit, ADR low), the address the firmware uses. If it answers elsewhere,
  correct `kAddress7BitAdrLow` / `kAddress7BitAdrHigh` in [tas3251.cpp](tas/main/tas3251.cpp) before stage 4.

## Stage 4: turn-on logic, power stage locked off

This runs the real start-up sequence with the hardware making sure U12 can't switch, whatever the firmware does.

- **Lock:** U14 5-6 shunt **off**, wire **U14-6 → GND** (fit the wire even if change 8 is done).
- Remove the U15-8 wire or the 1 kΩ from stage 2. Fit U15 3-4, 5-6 and 7-8, U14 1-2, 3-4 and 7-8, H2 13-14.
- Without change 8, GVDD comes on by itself while the ESP32 boots. That is harmless here, but do change 8 before stage 5.
- 5 V supply disconnected. PVDD 20 V, limit 300 mA; raise it to 500 mA if the board needs more once Wi-Fi is used.

- [ ] Log runs through CHECK_13V2 → ENABLE_12V → ENABLE_3V3_ANALOG → MUTE_I2C → … → READY, status LED green.
  Stopping at MUTE_I2C with an I²C error means U12 doesn't answer: repeat the scan (stage 3).
- [ ] TP3 goes to 12.0 V only after ENABLE_12V (with change 8).
- [ ] **U14-5** (the ESP32 side) is low during start-up and goes to 3.3 V at RELEASE_RESET. TP29 stays at 0 V.
- [ ] With change 8: while SW1 is held, U15-8 is < 0.4 V and TP3 falls to 0 V.
- [ ] Press SW1 ten times and power-cycle five times: it reaches READY every time.

/FAULT always reads high while RESET_AMP is low, so it proves nothing in this stage.

**Before leaving stage 4:**

- [ ] [Change 8](README-V1.0-V1.2.md#recommended-makes-the-board-behave-like-v13) done. Otherwise U12 switches during every ESP32 boot.
- [ ] **Solder the output inductors:** one per leg, four in total, all the same type: L7 *or* L8, L9 *or* L10, L11 *or* L12,
  L13 *or* L14. Never both of a pair. Fit them before the heatsink, while there is room.
- [ ] Check: U12 output to connector ≈ 0 Ω on each leg (TP20 → CN2-2, TP22 → CN2-1, TP24 → CN3-2, TP26 → CN3-1). No short
  between CN2-1 and CN2-2, CN3-1 and CN3-2, or any of them to GND or PVDD.
- [ ] **Mount the temporary heatsink** on U12 with thermal paste, wired to GND and touching nothing else.

## Stage 5: power stage on, no load

No speakers and no load. PVDD **20 V, limit 500 mA**. Remove the U14-6 wire, fit the U14 5-6 shunt.

⚠️ **Both speaker terminals of a channel sit at half of PVDD.** Never connect either one to GND, and never clip a scope
ground lead to one. Measure across the output with two probes (A − B) or a differential probe.

| Measure at READY | Expected | If not |
|---|---|---|
| Supply current | < 250 mA *(est.)* | Switch off |
| CN2-1, CN2-2, CN3-1, CN3-2 to GND | ≈ PVDD / 2 each | Leg without PWM: inductor, bootstrap cap |
| **Across CN2, across CN3 (DC)** | **< 60 mV** | **Don't connect a speaker** |
| TP20/22/24/26 (scope, short ground) | ≈ 600 kHz square wave | U13 shunt |
| TP28 (/FAULT) and U14-4 (/CLIP_OTW) | High | Read the fault registers |
| U12 temperature | See [cooling](#cooling-limits) | Switch off |

- [ ] First run 10 seconds, then 1 minute, then 10 minutes, checking the temperature after each. Repeat at 24 V.

## Stage 6: audio into a dummy load

Use an 8 Ω power resistor (≥ 25 W) per channel, not connected to GND. PVDD 20–24 V, limit 1 A.

- **Firmware needed first:** the current version sets no volume and never clears its I²C soft-mute, so it stays
  silent at READY. Add a low start volume (e.g. −60 dB) and the unmute.
- **I²S source** on U11, running before RESET_AMP is released. The
  [H2 → U11 test tone](tas/README.md#i2s-test-tone-h2-to-u11-patch) is an option, but isn't implemented yet.

- [ ] 1 kHz sine, slowly raised to about 1 W (2.8 V RMS across 8 Ω): clean on the scope, both channels, no fault.
- [ ] 10 minutes at 1 W with the temperature stable.
- [ ] Volume and mute work. DC across the output is still < 60 mV, also after switching off and on.

## Stage 7: speakers

- [ ] Stages 5 and 6 passed on **both** channels.
- [ ] Use cheap test speakers first. Connect them with the power off. Never connect a tweeter directly.
- [ ] Start at the lowest volume. Expect clicks and thumps at power-on and power-off until the pop-free firmware is
  finished; mute before switching off.

Stay at 20–24 V and low volume while the temporary heatsink is fitted.

## Stage 8: full PVDD, 35 V

- [ ] [Changes 6–7](README-V1.0-V1.2.md#must-do-before-running-at-full-pvdd-and-high-power) done: 1 µF bypass at the PVDD pins and the
  **final** heatsink, grounded.
- [ ] Set 35 V, **not 36 V**. Repeat stages 2a and 5 at 35 V first, from the current-limited supply.
- [ ] Check the SPK_OUT overshoot ([test 13](README-V1.0-V1.2.md#b-at-full-pvdd-35-v-needs-changes-67-or-a-v13-board)) before raising the power.
- [ ] Connect the UHP-500-36 only after F1 is the slow-blow type (change 10).

Then continue with the [V1.3 decision tests](README-V1.0-V1.2.md#2-tests-on-v10v11-before-v13-is-finalised).

---

## Cooling limits

U12 gets rid of its heat through the metal pad on top. Without a heatsink the datasheet gives 47.8 °C/W to ambient (on
TI's standard test board; this board will differ), so at 25 °C:

| State | Loss in U12 | Chip temperature without heatsink | Allowed without heatsink |
|---|---|---|---|
| Held in reset (stages 1–4) | ≈ 0.25 W | ≈ 35–40 °C | **Unlimited** |
| Switching, no audio, 24 V | ≈ 1.6 W *(est.)* | ≈ 100 °C | Avoid. **10 seconds at most** for a quick check |
| Switching, no audio, 35 V | ≈ 1.8 W | ≈ 110 °C | **No** |
| Playing audio | More, rising with power | Above the limit | **No** |

U12 warns at 125 °C (/CLIP_OTW low) and shuts down at 155 °C (/FAULT low). Treat both as a safety net, not a target.

**With the temporary heatsink,** go by temperature, not by time. Measure next to the chip with a thermocouple. An IR
thermometer reads bare metal far too low, so stick matt tape on the spot first.

- **Below 60 °C and stable:** keep going.
- **60–80 °C:** finish the measurement, then let it cool.
- **Above 80 °C, or still rising after 10 minutes:** switch off. A small fan helps a lot.

### What fits on V1.0

Measured from the V1.2 placement file, relative to U12. V1.0/V1.1 should be the same, but **check on the board before buying**.

| Mounting | Largest base | Limited by |
|---|---|---|
| Flat on U12 | **≈ 24 × 28 mm** (28 mm along the chip) | 1210 capacitors C62, C68, C17–C19 (up to 2.8 mm high, U12 is only ≈ 2.3 mm), header H3 |
| Raised on a ≈ 2 mm copper or aluminium spacer (≈ 10 × 18 mm) | **≈ 47 × 37 mm**, almost all of it towards the ESP32 side | C54/C55, headers H3 and U13, C4 |

The V1.3 heatsink (ATS-TI1OP-1099, 78 × 36 mm) **does not fit**: it hits C54/C55, H3, U13 and C40, and there are no holes for its screws.

**Suggested:** Aavid 374124B00035G, 23 × 23 × 18 mm with adhesive tape, shifted about 1.5 mm away from C54/C55 so it clears C62.
It covers TP21 and TP23, so do stage 2 first. The tape insulates, so add a GND wire to the heatsink.

| Air | Heatsink | U12 while switching without audio, 24 V *(est.)* |
|---|---|---|
| Still | 23.4 °C/W | ≈ 65–75 °C: short sessions only |
| Small fan (≈ 1 m/s) | 7.4 °C/W | ≈ 40 °C: fine for stages 5–7 at low volume |

**Use a small fan with it from stage 5.** It is not enough for long listening, high power or 35 V. For those, use the raised
version with a larger heatsink, or wait for V1.3. Parts: [mouser-order-list.md](mouser-order-list.md).

The bucks, LDOs and D5 need no heatsink in any stage.
