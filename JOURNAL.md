# December 18, 2026: Planning the drone

I started with a boba-fetching drone and pivoted the same day to a drone that runs autonomous missions. The airframe is the same either way, only the software changes. I picked a 7 inch, 6S design with ArduPilot and a Raspberry Pi 5 for vision, then made a whiteboard and a parts list.

![First full model](cad-output/renders/view_front_left.png)

# December 18, 2026: Detailed electronics

The first CAD looked fake, so I rebuilt every electronic part from datasheet dimensions: the flight controller, ESC, Pi, camera, GPS, flow sensor and receiver. I also added enclosures, a wiring diagram and the ESC power stage schematic. Now all four motors are visible.

![Pi 5 with cover off](cad-output/renders/closeup_pi5_cover_off.png)

# December 18, 2026: Checks and exports

I ran an interference check across 338 part pairs and found no collisions. The model weighs about 1.49 kg with the center of gravity near the middle. I painted it all black and exported STEP files for Onshape.

![Exploded view](cad-output/renders/exploded_view.png)

# December 18, 2026: Cost breakdown

I priced every part. The full build comes to about $1,792 with shipping, tax and contingency. The carbon plate cutting still needs a real quote.

![Wiring diagram](cad-output/circuits/system_wiring_diagram.png)

# December 19, 2026: Checking every part before buying

I went through the parts list one item at a time against the real store listings. Several were wrong: the ESC was the wrong mounting size, the flow sensor had a newer version, and the power module was cheaper bundled with the flight controller. I also added a fireproof battery bag and a hex driver set.

![Full model](cad-output/renders/view_front_left.png)
