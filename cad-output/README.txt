BOBA DRONE / AUTONOMOUS MISSION QUAD - CAD PACKAGE (rev B: detailed electronics)
Units mm, +X forward, +Y left, Z up, Z=0 underside of the bottom plate.

drone_assembly.step        full colored assembly, 260 named parts
electronics/               one STEP per device + all_electronics.step
  esc_4in1, pixhawk_6c_mini (2-part case + board), raspberry_pi5_with_cover, camera_global_shutter,
  gps_m10, mtf01_flow_tof, elrs_receiver, power_module_bec, battery_xt60_leads
circuits/                  system_wiring_diagram, esc_power_stage, harness_table (PNG + SVG)
renders/                   all-motor views, underside, exploded, close-ups of every board
stl/                       printed parts incl. the Pi 5 cover
drone.glb, BOM.csv, payload_reference.step

LIVERY: all-black (matte black parts with faint tonal steps; renders on gray backdrop).

CHECKS: 0 collisions between different devices (338 candidate pairs); embedded features inside one
device (lens barrel/focus ring, connector in housing) intentionally overlap. Prop clearance 8 mm to guards.
Mass about 1490 g, CG (0.2, 0.3, 28.7) mm.

HONESTY: vendor STEP files could not be downloaded here. Boards are built to datasheet outer dimensions
with representative component layouts (not the real PCB layouts). Pixhawk connector types and pin counts
come from the Holybro ports page; positions are approximate. ESC, BEC, GPS, camera layouts are generic.
Pi hole pattern fixed to the real 58 x 49 (3.5 mm from the front edge).
