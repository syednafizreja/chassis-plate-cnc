# Decisions

## README boards

The previous page rounded the corner leftovers to 18.2 mm2 and 17.6 mm2 and did not show the extra area. Running `simulate_nc.py` on `chassis_plate_acrylic.nc` prints 18.15 mm2 against a theory of 17.61 mm2, and 0.538 mm2 beyond the 3 mm round cutter. Gouge, wrongful through-cut, and the 2.9 mm scrap band are 0.000 mm2. The page now uses that print. The pictures were linked under `docs/` but they sit at the repository root, so the links point there. `scripts/make_readme_boards.py` checks the locked strings, rejects an em dash, and checks that text stays off the drawing.
