# Autonomous Mission Quadcopter

A 7 inch, 340 mm, 6S quadcopter built to fly missions on its own. It started as a boba delivery drone and became a general platform for autonomous tasks.

An ArduPilot flight controller (Pixhawk 6C Mini) flies it. A Raspberry Pi 5 with a global-shutter camera handles vision and decisions. GPS and an optical flow sensor let it hold position, even indoors. A servo hook picks up and drops small payloads.

![Full model](cad-output/renders/view_front_right.png)

**Onshape CAD:** [Open the model in Onshape](https://cad.onshape.com/documents/199b52ee695484553076b573/w/19d773ce79bef1a0947cee76/e/ffe922590b9f47bf8834c472?renderMode=0&uiState=6b26d3f585a55f7dfb1bdce6)

## Design

- Frame printed in carbon fiber nylon (PA12-CF): four arms bolted to a printed center body, plus a top plate (CAD currently shows the carbon plate version)
- Custom 3D printed parts: legs, prop guards, Pi cover, bulkhead, GPS mast, flow sensor bracket, flight controller carrier (PETG), foot pads (TPU), payload hook (nylon)
- 260 CAD parts, every electronic component modeled from datasheet dimensions (size and mounting holes match, fine detail does not)
- 0 collisions across 338 checked part pairs, about 1.49 kg total, center of gravity near the middle of the frame
- Built as code with CadQuery, so changing one parameter rebuilds the whole drone

![Exploded view](cad-output/renders/exploded_view.png)

## Wiring

![Wiring diagram](cad-output/circuits/system_wiring_diagram.png)

ESC power stage: `cad-output/circuits/esc_power_stage.png`. Harness table: `cad-output/circuits/harness_table.png`.

There is no custom PCB in this build. Every board is an off-the-shelf part.

## Files

- Onshape document: see the link at the top
- `cad-source/`: CadQuery scripts that generate the model. Run `assemble.py` to rebuild everything.
- `cad-output/drone_assembly.step`: full assembly including electronics
- `cad-output/electronics/`: one STEP file per electronic part
- `onshape-import/`: STEP files ready to import into Onshape
- `cad-output/stl/`, `cad-output/drone.glb`, `cad-output/renders/`: meshes and renders
- `cad-output/cad-parts-list.csv`: all CAD parts with mass
- `docs/drone-cost-breakdown.xlsx`: cost breakdown spreadsheet
- `JOURNAL.md`: build journal

## Bill of materials

Full purchase list with prices and links: [BOM.csv](BOM.csv). Total with shipping, tax and contingency: **$1,550.69**. Lines marked "estimate" are typical market prices, not quotes.
