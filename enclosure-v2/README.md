# Right Hand Cocktail TV: enclosure v2 (7")

![front](out/render_front.png)

A retro 80s / Memphis TV enclosure for the **TJC8048X370_011R** 7" resistive
display (800×480). It replaces the 5" NX8048K050 build. The resolution is the
same, so the existing Nextion artwork in `../nextion-assets/` still fits.

Inside: TJC display, ESP32 DevKit (38-pin), 3× 18650 (3S, 12.6 V) with BMS,
5 V buck converter, Ø40 mm speaker, a rotary ON/OFF switch behind the top knob,
and a DC charge jack on the back.

## Files

| Path | What |
|---|---|
| `tv_enclosure.py` | Parametric model (CadQuery). Every dimension is a named constant at the top. |
| `render.py` | Blender preview renders. |
| `out/stl/` | Print-ready STL, already oriented for printing. `_x2` / `_x4` = print that many. |
| `out/step/` | The same parts as STEP for Fusion 360 / FreeCAD. |
| `out/tv_assembly.step` | The full coloured assembly. |
| `out/tv_client_preview.obj` (+ `.mtl`) | Assembled TV in full colour, for showing the client (opens in colour in Bambu Studio). |
| `out/render_*.png` | Preview renders (front, left, straight, corner, bolt, bolt pocket, grille, back open). |
| `bolt_shape.py` | 2D outline of the zig-zag corner bolt. The top bolt is `TB_PTS` in `tv_enclosure.py`. |

Rebuild after changing a parameter:

```bash
python -m venv .venv-cad && .venv-cad/Scripts/pip install cadquery
.venv-cad/Scripts/python enclosure-v2/tv_enclosure.py
"C:/Program Files/Blender Foundation/Blender 5.0/blender.exe" -b -P enclosure-v2/render.py
```

The script also checks that no parts overlap, including against reference
models of the display, speaker and cells, and exits non-zero if any do.

## Overall size

290 W × 176 H × 150 D mm for the body. About 204 mm tall including the base
and feet, and about 324 mm to the antenna tips. The largest print is the body
(286 × 176 mm footprint), which needs a **300 × 300 bed**.

## Parts and print settings

PLA or PETG, 0.2 mm layers, 3 walls, 15 % infill unless noted.

| Part | Colour | Qty | Notes |
|---|---|---|---|
| body | turquoise | 1 | Front face down, as exported. Turn on supports for the vent slots, the floor bosses and the 1.5 mm deep grille pocket; "build-plate only" is enough. ~12 h. |
| bezel | purple | 1 | Front face down. No supports (the CRT bowl stays under ~48°). |
| back_cover | turquoise | 1 | Outside face down. |
| control_panel | white | 1 | Front face down. |
| speaker_grille | yellow | 1 | Front face down. Sits 1.5 mm deep in the body. |
| knob_base_power / knob_base_dummy | pink | 1 + 1 | As exported. |
| knob_cap | yellow | 2 | Glued onto the knob hub. |
| antenna_dome | yellow | 1 | Flat side down. |
| antenna_tip | pink | 2 | Flat side down. |
| antenna_rod_optional | – | 2 | Better: 5 mm aluminium or chrome rod cut to 140 mm. |
| base_plinth | pink | 1 | Exported upside down (top face on the bed). |
| foot_front_left / _right, foot_back_left / _right | yellow | 1 each | Each foot matches its own corner. Print with the peg pointing up, as exported. |
| electronics_tray | white | 1 | |
| deco_bolt_corner | pink | 1 | The big zig-zag bolt that wraps the front-left corner. It is shaped to fit the body exactly. Print it with the side part flat on the bed, as exported. |
| deco_bolt_top | pink | 1 | Glue it into the engraved pockets in the bezel (1.5 mm deep) and the body (1 mm deep), **after** the bezel and control panel are screwed on. Print face down, as exported. |
| deco_triangle, deco_dot | yellow / pink | 1 each | Glue-on. The renders show where they go. |
| deco_checker_front, deco_checker_vertical | white + black | 1 each | Pause/change filament at **z = 1.6 mm** to black (or use AMS), so the raised squares come out black. |
| deco_checker_wrap_left, deco_checker_wrap_right | white + black | 1 each | Curved pieces that carry the band around the front corners and along the sides. Print standing up, as exported, with a brim. A filament change by height does not work here: colour the raised squares with the Bambu paint tool (AMS) or paint them by hand. |

The Memphis speckle pattern is meant to be painted (paint pen or splatter) or
applied as vinyl, not modelled.

## Hardware (BOM)

| Item | Qty |
|---|---|
| M3 heat-set inserts (OD 4.6, L 5.7), holes are Ø4.0 | 22 |
| M3 × 8 pan head (display, tray, back cover) | 12 |
| M3 × 12 pan head (plinth → body, feet → plinth) | 8 |
| M3 × 8 self-tapping / plastite (panel, bezel) | 6 |
| M3 × **5** self-tapping / plastite (grille; longer screws come through the front) | 2 |
| Black speaker cloth, about 50 × 46 mm, max 0.3 mm thick | 1 |
| Potentiometer with SPST switch, 24 mm body, M7 bushing, 6 mm D-shaft (e.g. WH138/RV24 "with switch"), **or** a rotary switch with a 6 mm D-shaft. Change `SWITCH_BUSHING_D` if the bushing is 3/8" (9.8 mm). | 1 |
| Panel DC jack 5.5 × 2.1 mm. **Measure its thread** and set `DC_JACK_D` (default 8 mm). | 1 |
| Ø40 mm 4–8 Ω speaker, ≤ 2 W, with a PH1.25 2-pin lead for the TJC | 1 |
| 3× 18650 cells + 3S BMS (with balance leads) | 1 set |
| Buck converter 12.6 V → 5 V, ≥ 3 A (LM2596 / XL4015 / MP1584 module) | 1 |
| ESP32 DevKit 38-pin | 1 |
| 5 mm rod 140 mm (antenna), velcro strap (battery), thin foam tape | |

## Assembly

1. Press the heat-set inserts into the bezel (4), the body (4 display
   standoffs, 4 back-cover bosses, 4 tray standoffs, and 4 plinth bosses from
   underneath), the antenna dome and the plinth legs (from underneath).
2. **Bezel → body (do this first).** Push the bezel's rear lip into the screen
   opening. Screw it on from inside with 4 × M3 × 8 through the holes around the
   opening. The display covers these screws afterwards.
3. **Display → body.** Lay the TJC face-first onto the 4 standoffs on the inside
   of the front wall. Fix it with 4 × M3 × 8 through its corner holes. The XH
   power/serial connector ends up on the **left** (seen from the front). Add
   0.5 mm foam tape around the opening if the screen rattles.
4. **Switch.** Fit the pot/switch from inside through the top hole, and
   tighten its nut in the recess on the front of the panel. Trim the shaft so
   the knob sits ~1 mm off the panel.
5. **Panel and grille.** Lay the black speaker cloth in the grille pocket and
   put the grille on top (keep the cloth clear of the two screw holes). Screw
   both parts on from inside: M3 × 8 for the panel, M3 × 5 for the grille. Glue
   the dummy knob's pin into the lower hole. Press and glue the yellow caps onto
   both knob hubs.
6. **Speaker.** Hot-glue the Ø40 speaker into the ring behind the grille, then
   plug it into the TJC speaker socket.
7. **Electronics tray.** Strap the battery pack into the cradle with velcro
   through the slots. Mount the BMS, buck converter and ESP32 on the 10 mm hole
   grid with M3 / M2.5 screws, standoffs or zip ties. Screw the tray onto the 4
   floor standoffs.
8. **Antenna.** Screw the dome on from inside (M3 × 8 through the top). Glue
   the rods into the dome and the tips onto the rods.
9. **Base.** Screw the plinth to the body from underneath (M3 × 12 into the
   floor inserts). Then push each foot's peg into the screw recess of its leg
   and fix it with one M3 × 12. The feet cover the plinth screws.
10. Fit the DC jack in the back cover, wire everything up, and close the back
    with 4 × M3 × 8.

## Wiring

```
DC jack (+) ── BMS P+/C+         DC jack (−) ── BMS P−/C−
BMS B−/B+ + balance leads ── 3S pack
BMS P+ ── ON/OFF switch (top knob) ── buck IN+      BMS P− ── buck IN−
buck 5V OUT ── TJC +5V (XH pin 4) and ESP32 5V/VIN
GND common ── TJC GND (pin 1), ESP32 GND
ESP32 TX2 (GPIO17) ── TJC RX (pin 2)     ESP32 RX2 (GPIO16) ── TJC TX (pin 3)
TJC speaker socket (PH1.25) ── Ø40 speaker
```

* Set the buck output to **5.1 V before** connecting the display. The TJC
  accepts 4.7–7 V.
* **Charge only with a 12.6 V Li-ion CC/CV charger** (1–2 A). A plain 12 V
  adapter will not fill the pack, and a higher voltage can damage it. The BMS
  protects the cells but does not regulate the charging.
* Runtime: the display (~0.5 A at 5 V) plus the ESP32 draws ~3.5 W, so a
  2500 mAh 3S pack (~27 Wh) runs about 6–7 h.

## Display reference (from the TJC datasheet V1.2)

PCB 181 × 108 × 1.6 mm. LCD glass 164.9 × 100 (centred on the PCB). Visible
area 154.08 × 85.92, which sits 11.97 mm from the left (connector) edge and
9.30 mm from the bottom edge. Mounting holes 4 × Ø3.2 on a 174.6 × 101.6 grid
(3.2 mm from each edge). The touch-panel front to PCB front stack is 7.48 mm,
with back components up to 6 mm. The power/serial connector is an XH2.54 4-pin
(GND, RX, TX, +5V) on the left short edge. The microSD slot is on the back near
the right short edge.
