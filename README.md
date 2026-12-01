# chassis-plate-cnc

![A 160 by 130 mm acrylic plate with 15 mm corner cuts, a centre slot, four side windows and two triangular cut-outs. The program takes two passes down to Z-4.2. A height-map check finds 0 mm2 gouged on the finished face.](assets/hero.svg)

Fanuc-style G-code for the 160 by 130 mm mounting plate of a two-shaft, four-wheel training vehicle. The origin is the lower-left corner of the finished plate. The program is 289 lines. Paths are tool-centre paths, already offset, so the file does not use cutter compensation.

## The part

Measured from the drawing.

| Feature | Geometry |
| --- | --- |
| Outline | 160 by 130 mm, four corner cuts of 15 by 15 mm |
| Centre slot | 4 by 50 mm, X78 to 82, Y40 to 90 |
| Side windows | four, each 12 by 6 mm |
| Lightening cut-outs | two triangles, 40 mm wide by 15 mm high |
| Sheet | cast acrylic, 4 mm assumed. The drawing allows 3 to 5 mm |

The drawing labels the corners R5. They are drawn as straight 15 by 15 mm chamfers, and the program follows the drawing. Change `CHAMFER` in the generator if the part differs.

![Code screenshot](code_screenshot.png)

## Machining

![Four pieces. The plate is 160 by 130 mm. Both cutters run at 8000 rpm. Depth is Z-4.2 in two passes of 2.1 mm, about 7.5 min. The finished face is gouged 0 mm2. Corner leftovers are 18.15 mm2 against a theory of 17.61 mm2.](assets/pieces.svg)

| Op | Tool | Cuts |
| --- | --- | --- |
| 1 | T02, 3 mm single-flute carbide | two triangles, the centre slot, four side windows |
| 2 | T01, 6 mm single-flute carbide | the outline, cut last so the part stays attached |

Both spindles are 8000 rpm. The 3 mm cutter feeds at 350 mm/min, ramp 200 mm/min. The 6 mm cutter feeds at 600 mm/min, ramp 250 mm/min. Two passes of 2.1 mm reach Z-4.2, which is the 4 mm sheet plus 0.2 mm into the spoilboard. Every feature ramps in at 4 degrees. The outline runs clockwise and the internal features run counter-clockwise, with the spindle clockwise. The triangles are cleared from the inside in rings at half the tool diameter, and the finishing ring is last. The program header estimates 7.5 min of cutting.

## Limits

![Six limits. The corners are 15 mm chamfers, not the R5 label. Thickness is assumed 4 mm. Feeds are starting values. 0.538 mm2 is left beyond the 3 mm round cutter. The check is a height map, not a machine cut.](assets/limits.svg)

`simulate_nc.py` reads only the program, cuts a 0.05 mm height map, and compares it with the drawing.

| Check | Result |
| --- | --- |
| Finished face gouged | 0.000 mm² |
| Plate cut through where it should stay | 0.000 mm² |
| Scrap within 2.9 mm of the outline left uncut | 0.000 mm² |
| Rapid XY moves below Z1 | 0 |
| Deepest Z | -4.200 mm |
| Max depth of cut, 3 mm and 6 mm | 2.10 mm |
| Left in the feature corners | 18.15 mm², theory 17.61 mm² |
| Left beyond what the 3 mm round cutter can reach | 0.538 mm² |

This is a height map, not a cut on a machine. Dry-run 20 mm above the part, then single block, before cutting. Feeds depend on the machine, the cutter and the sheet. Air blast or mist only. No flood coolant, and no dwelling in the cut.

## Setup

Work offset: X0 Y0 at the lower-left corner of the finished plate, Z0 on the top face. The blank is at least 180 by 150 mm, with the plate centred, on a spoilboard. Hold it with tape or with clamps in the frame only. The 6 mm cutter reaches 6 mm outside the plate, so keep clamps at least 8 mm away. T01 is the 6 mm cutter. T02 is the 3 mm cutter. Every coordinate in the program has a decimal point.

## Run

```bash
pip install -r requirements.txt
python generate_chassis_plate.py
python simulate_nc.py chassis_plate_acrylic.nc preview.png
```

The generator uses only the standard library. The simulator needs NumPy and Matplotlib. Part size, thickness, feeds, depth and ramp angle are constants at the top of `generate_chassis_plate.py`.

![Simulated tool-centre paths and the resulting plate. The finished face is not gouged.](preview.png)

## Another controller

The file uses a Fanuc-style tool change, length offset and return to the machine home. Check those blocks before running it on another control.

## Licence

There is no licence file in this repository.
