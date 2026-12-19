from ecommon import *
from params import *
from eboards import C
import math

# ------------------------------------------------------------------ global-shutter camera on the front bulkhead
def camera(xf_face, z_c=25.0):
    px = xf_face + 1.8                    # PCB rear face
    pcb = W("XY").box(1.6, 25, 24, centered=(True, True, True)).translate((0, 0, 0))
    pcb = W("YZ").rect(25, 24).extrude(1.6).translate((px, 0, z_c)).edges("|X").fillet(2.0)
    for sy in (-1, 1):
        for sz in (-1, 1):
            pcb = pcb.cut(W("YZ").circle(1.1).extrude(3).translate((px - 0.5, sy * 10.5, z_c + sz * 10.0)))
    ic, silver, gold, white, tan, res, hous = [Grp() for _ in range(7)]
    fx = px + 1.6
    sy_ = 0
    hous.box(6.0, 14.0, 5.0, xf_face + 0.0 + 0, 0, 0) if False else None
    # FFC connector (rear face), plus ribbon stub
    hous_b = Grp()
    hous_b.box(3.0, 14.5, 2.6, px - 1.6 - 0.0 + 0.0, 0, z_c - 8.5) if False else None
    ffc = Grp(); ffc.box(1.5, 13.4, 3.2, px - 0.8, 0, z_c - 8.0)
    rib = Grp(); rib.box(0.25, 12.5, 11.0, px - 0.8, 0, z_c - 8.0 - 11.0 + 1.6)
    # sensor package + lens holder + M12 barrel with thread rings, focus ring, front glass
    holder = W("YZ").rect(14, 14).extrude(7.0).translate((fx, 0, z_c)).edges("|X").fillet(1.0)
    sensor = Grp(); sensor.box(1.2, 9.0, 8.0, fx - 0.1, 0, z_c - 4.0) if False else None
    ic.box(1.3, 9.2, 7.8, fx + 0.65, 0, z_c - 3.9)
    barrel = Grp(); barrel.cyl(12.0, 11.0, fx + 7.0, 0, z_c, axis=(1, 0, 0))
    barrel.cyl(12.0, 11.0, fx + 7.0, 0, z_c, axis=(1, 0, 0))
    for k in range(7):
        silver.add(ring(12.8, 11.6, 0.45, 0, 0, 0).translate(V(fx + 7.4 + k * 1.2, 0, z_c)).rotate(V(fx + 7.4 + k * 1.2, 0, z_c), V(fx + 7.4 + k * 1.2, 0, z_c + 1), 90) if False else
                   cq.Solid.makeCylinder(6.4, 0.45, V(fx + 7.2 + k * 1.2, 0, z_c), V(1, 0, 0)).cut(cq.Solid.makeCylinder(5.8, 0.45, V(fx + 7.2 + k * 1.2, 0, z_c), V(1, 0, 0))))
    focus = Grp(); focus.cyl(17.0, 4.0, fx + 15.0, 0, z_c, axis=(1, 0, 0))
    glass = Grp(); glass.cyl(8.6, 0.6, fx + 19.0, 0, z_c, axis=(1, 0, 0))
    iris = ring(10.2, 8.6, 0.6, 0, 0, 0)
    silver.add(cq.Solid.makeCylinder(5.1, 0.6, V(fx + 19.0, 0, z_c), V(1, 0, 0)).cut(cq.Solid.makeCylinder(4.3, 0.6, V(fx + 19.0, 0, z_c), V(1, 0, 0))))
    cs = Grp()
    for sy in (-1, 1): cs.cyl(2.0, 0.3, px + 1.6, sy * 10.5, z_c + 10.0, axis=(1, 0, 0))
    kb = [(-99, 99, -3, 3)]
    # a few passives on the rear face as dots
    for i in range(10): res.box(0.4, 1.0, 0.5, px - 0.5 - 0.2, -9 + i * 2.0, z_c + 7.5) if False else None
    for i in range(8): tan.box(0.4, 1.6, 0.8, px - 1.0, -9 + i * 2.3, z_c + 9.0)
    for i in range(4): res.box(0.4, 1.6, 0.8, px - 1.0, -7 + i * 4.5, z_c + 6.5)
    parts = [("camera_pcb", pcb, C["pi_green"], "Global shutter camera board (Pi GS class, 25 x 24)", 8.0, "approx"),
             ("camera_sensor", ic.wp(), C["ic"], "Global shutter image sensor", 3.0, "approx"),
             ("camera_lens_holder", holder, (.07, .07, .08), "M12 lens holder", 2.0, "approx"),
             ("camera_lens_barrel", barrel.wp(), (.12, .12, .14), "M12 lens barrel", 3.0, "approx"),
             ("camera_lens_threads", silver.wp(), C["silver"], "M12 thread rings + iris", 0.0, "approx"),
             ("camera_focus_ring", focus.wp(), (.05, .05, .06), "Lens focus ring", 1.0, "approx"),
             ("camera_front_glass", glass.wp(), (.28, .20, .55, .8), "Coated front element", 0.0, "approx"),
             ("camera_ffc_connector", ffc.wp(), (.85, .82, .70), "22-pin FPC connector (camera)", 0.0, "approx"),
             ("camera_ffc_ribbon", rib.wp(), (.90, .70, .35), "FFC ribbon stub (route to Pi CSI port in harness)", 0.0, "approx"),
             ("camera_gold", cs.wp(), C["gold"], "Camera mounting pads", 0.0, "approx"),
             ("camera_passives", tan.wp(), C["tan"], "Camera passives", 0.0, "approx"),
             ("camera_resistors", res.wp(), C["res"], "Camera resistors", 0.0, "approx")]
    return parts

# ------------------------------------------------------------------ GPS (Holybro M10 class puck on the mast tray)
def gps(cx, cy, z):
    base = W("XY").circle(20).extrude(10).translate((cx, cy, z)).faces(">Z").edges().fillet(3.0)
    cap = W("XY").circle(17.5).extrude(2.2).translate((cx, cy, z + 10))
    groove = ring(36.0, 34.6, 0.5, cx, cy, z + 9.9)
    patch = Grp(); patch.box(25, 25, 1.8, cx, cy, z + 12.2)
    silver = Grp(); silver.box(23.0, 23.0, 0.15, cx, cy, z + 14.0)
    arrow = Grp(); arrow.box(10, 1.8, 0.2, cx, cy, z + 14.2); arrow.add(W("XY").polyline([(cx + 8, cy - 3), (cx + 13, cy), (cx + 8, cy + 3)]).close().extrude(0.2).translate((0, 0, z + 14.2)))
    sw = Grp(); sw.box(9.0, 8.0, 5.0, cx + 21.5, cy, z + 1.5)      # safety switch bump
    red = Grp(); red.cyl(3.6, 1.2, cx + 21.5, cy, z + 6.5)
    led = Grp(); led.cyl(1.4, 0.6, cx + 11, cy - 17, z + 10.2) ; led.cyl(1.4, 0.6, cx + 11, cy + 17, z + 10.2)
    cab = Grp(); tube(cab, [(cx - 20, cy, z + 3.5), (cx - 28, cy, z + 3.5), (cx - 32, cy - 2, z - 2.0)], 2.2)
    conn = Grp(); conn.box(4.2, 12.0, 5.0, cx - 21.5, cy, z + 1.0)
    return [("gps_base", base, (.92, .92, .91), "Holybro M10 GPS (compass + safety switch), puck housing", 18.0, "approx dims; verify Holybro dimension page"),
            ("gps_cap", cap, (.14, .14, .16), "GPS top cover", 0.0, "approx"),
            ("gps_groove", groove, (.2, .2, .22), "GPS seam ring", 0.0, "approx"),
            ("gps_patch", patch.wp(), (.85, .80, .55), "GPS ceramic patch 25 x 25", 0.0, "25 x 25 patch (Holybro spec)"),
            ("gps_patch_metal", silver.wp(), C["silver"], "GPS patch ground plane", 0.0, "approx"),
            ("gps_arrow", arrow.wp(), (.08, .08, .08), "GPS direction arrow", 0.0, "approx"),
            ("gps_safety_switch", sw.wp(), (.12, .12, .14), "GPS safety switch housing", 0.0, "approx"),
            ("gps_safety_button", red.wp(), C["red"], "GPS safety button", 0.0, "approx"),
            ("gps_leds", led.wp(), (.15, .85, .25), "GPS status LEDs", 0.0, "approx"),
            ("gps_connector", conn.wp(), C["black"], "GPS 10-pin JST-GH plug", 0.0, "Holybro ports page"),
            ("gps_cable_stub", cab.wp(), (.10, .10, .10), "GPS cable stub (10-wire)", 2.0, "approx")]

# ------------------------------------------------------------------ MTF-01 optical flow + ToF (lens faces down)
def mtf01(fx, zbot):
    body = W("XY").box(29.3, 17, 11, centered=(True, True, False)).translate((fx, 0, zbot)).edges("|Z").fillet(1.5)
    pcb_win = W("XY").box(25.0, 13.0, 0.3, centered=(True, True, False)).translate((fx, 0, zbot + 11 - 0.3))
    lens = W("XY").circle(4.4).extrude(3.2).translate((fx - 6, 0, zbot - 3.0))
    ring_ = ring(10.0, 8.8, 1.0, fx - 6, 0, zbot - 1.0)
    glass = Grp(); glass.cyl(6.6, 0.5, fx - 6, 0, zbot - 3.3)
    tof = W("XY").box(8.5, 9.5, 2.0, centered=(True, True, False)).translate((fx + 7, 0, zbot - 1.5))
    aper = Grp(); aper.cyl(2.6, 0.3, fx + 7, -2.4, zbot - 1.7); aper.cyl(2.6, 0.3, fx + 7, 2.4, zbot - 1.7)
    conn = Grp(); conn.box(3.8, 8.2, 3.5, fx + 29.3 / 2 - 1.4, 0, zbot + 3.5); 
    pins = Grp()
    for i in range(6): pins.box(0.4, 0.4, 0.3, fx + 29.3 / 2 + 0.6, (i - 2.5) * 1.25, zbot + 6.5)
    wire = Grp(); tube(wire, [(fx + 29.3 / 2 + 2.0, 0, zbot + 5.2), (fx + 29.3 / 2 + 10, 0, zbot + 5.2), (fx + 29.3 / 2 + 14, 0, zbot + 11)], 2.0)
    return [("mtf01_body", body, (.08, .08, .09), "MicoAir MTF-01 optical flow + ToF", 4.5, "datasheet:29.3x17x15, 4.5 g"),
            ("mtf01_pcb_window", pcb_win, (.05, .15, .08), "MTF-01 board visible through vent", 0.0, "approx"),
            ("mtf01_flow_lens", lens, (.02, .02, .02), "MTF-01 flow camera lens", 0.0, "datasheet"),
            ("mtf01_flow_ring", ring_, C["silver"], "MTF-01 lens retaining ring", 0.0, "approx"),
            ("mtf01_flow_glass", glass.wp(), (.25, .20, .50, .85), "MTF-01 lens glass", 0.0, "approx"),
            ("mtf01_tof", tof, (.45, .05, .06), "MTF-01 ToF window (IR filter red)", 0.0, "datasheet"),
            ("mtf01_tof_apertures", aper.wp(), (.04, .04, .05), "MTF-01 ToF TX/RX apertures", 0.0, "approx"),
            ("mtf01_connector", conn.wp(), C["black"], "MTF-01 JST-GH plug", 0.0, "approx"),
            ("mtf01_pins", pins.wp(), C["gold"], "MTF-01 connector pins", 0.0, "approx"),
            ("mtf01_cable", wire.wp(), (.10, .10, .10), "MTF-01 cable stub", 1.0, "approx")]

# ------------------------------------------------------------------ ELRS receiver under heat shrink + ceramic antenna wire
def rx(x, y, z):
    pcb = W("XY").box(14, 10, 1.0, centered=(True, True, False)).translate((x, y, z + 0.8))
    ic = Grp(); ic.box(4.0, 4.0, 0.9, x - 2, y, z + 1.8); ic.box(3.0, 3.0, 0.8, x + 3.5, y + 1.5, z + 1.8)
    sil = Grp(); sil.box(2.5, 2.0, 0.7, x + 3.5, y - 2.5, z + 1.8)
    gold = Grp()
    for i in range(4): gold.box(1.2, 1.0, 0.08, x - 6.3, y - 3.5 + i * 2.3, z + 1.8)
    shrink = W("XY").box(18, 12.6, 3.6, centered=(True, True, False)).translate((x + 1, y, z)).edges("|Z").fillet(1.2).faces(">Z").edges().fillet(0.9)
    shrink = shrink.cut(W("XY").box(17.0, 11.6, 3.0, centered=(True, True, False)).translate((x + 1, y, z + 0.2)))
    ant = Grp(); tube(ant, [(x + 10, y, z + 1.8), (x + 12, y, z + 1.8), (x + 12, y - 26, z + 1.8)], 1.5)
    return [("rx_pcb", pcb, (.05, .15, .12), "ELRS 2.4 GHz receiver PCB", 1.2, "approx"),
            ("rx_ics", ic.wp(), C["ic"], "ELRS ESP8285 + SX1281", 0.0, "approx"),
            ("rx_crystal", sil.wp(), C["silver"], "ELRS crystal", 0.0, "approx"),
            ("rx_pads", gold.wp(), C["gold"], "ELRS solder pads", 0.0, "approx"),
            ("rx_heatshrink", shrink, (.2, .35, .75, .45), "ELRS receiver heat-shrink sleeve (translucent)", 0.8, "approx"),
            ("rx_antenna", ant.wp(), (.92, .92, .92), "ELRS antenna sleeve (dipole)", 1.0, "approx")]

# ------------------------------------------------------------------ power module / 5 V BEC board (replaces generic PM block)
def power_module(x, y, z):
    pcb = W("XY").box(20, 34, 1.4, centered=(True, True, False)).translate((x, y, z)).edges("|Z").fillet(1.5)
    ic, silver, gold, white, tan, res = [Grp() for _ in range(6)]
    ic.box(5, 5, 1.6, x + 2, 4, z + 1.4)                    # buck controller
    ic.cyl(9.0, 5.0, x - 3, 8, z + 1.4)                     # inductor
    silver.cyl(8.0, 8.0, x - 1, -8, z + 1.4); silver.cyl(8.0, 0.2, x - 1, -8, z + 9.4)
    for s in (-1, 1): gold.box(5, 4, 0.08, x - 6, s * 13.0, z + 1.4); gold.box(5, 4, 0.08, x + 6, s * 13.0, z + 1.4)
    ic.box(4.2, 10.0, 4.3, x + 7.0, 0, z + 1.4)             # 6-pin GH out (POWER1)
    for i in range(6): gold.box(0.4, 0.4, 0.5, x + 7.0 + 1.2, (i - 2.5) * 1.25, z + 5.7)
    res.box(6.3, 3.2, 0.8, x + 1, -2, z + 1.4)
    kb = [(x - 8, x + 3, -3, 3)]
    scatter(res, tan, 20, x - 9, x + 9, -16, 16, z + 1.4, [(x - 10, x + 10, -17, -3), (x + 4.5, x + 10, -6, 6), (x - 8, x + 4, 5, 12), (x - 6, x + 6, 11, 17)], 41)
    return [("pm_pcb", pcb, (.05, .22, .12), "Power module / 5 V BEC board (PM-class, verify vendor)", 14.0, "approx"),
            ("pm_ics", ic.wp(), C["ic"], "BEC controller, inductor, POWER1 connector", 3.0, "approx"),
            ("pm_cap", silver.wp(), C["silver"], "BEC output electrolytic", 3.0, "approx"),
            ("pm_pads", gold.wp(), C["gold"], "BEC pads and POWER1 pins", 0.0, "approx"),
            ("pm_passives", tan.wp(), C["tan"], "BEC passives", 0.0, "approx"),
            ("pm_shunt", res.wp(), C["res"], "BEC shunt resistor", 0.0, "approx")]

# ------------------------------------------------------------------ battery XT60 + main power leads to the ESC pads
def power_leads(bat_front_x, bat_zc, esc_pad_x, pad_y=6.0, z_esc=9.6, run_x=84.0):
    xt = Grp(); body = Grp(); wires_r = Grp(); wires_k = Grp(); bare = Grp()
    for s in (-1, 1):
        xt.box(16.0, 8.0, 16.0, bat_front_x + 8.0, 0, bat_zc - 8.0) if s == 1 and False else None
    plug = W("XY").box(16.0, 15.6, 8.0, centered=(True, True, True)).translate((bat_front_x + 8.0, 0, bat_zc)).edges("|X").fillet(1.2)
    zc = bat_zc
    for s, grp in ((-1, wires_k), (1, wires_r)):
        yy = s * 3.6
        pts = [(bat_front_x + 16.0, yy, zc), (run_x, yy, zc), (run_x, yy, z_esc + 3.0), (esc_pad_x + 1.0, s * pad_y, z_esc + 3.0)]
        tube(grp, pts, 4.0)
        bare.cyl(3.0, 3.0, esc_pad_x + 1.0, s * pad_y, z_esc, axis=(0, 0, 1)) if False else bare.cyl(3.4, 3.0, esc_pad_x + 1.0, s * pad_y, z_esc + 0.0)
    return [("xt60_plug", plug, (.95, .78, .10), "XT60 connector (battery side, yellow housing)", 6.0, "catalog XT60 15.6 x 8 x 16"),
            ("lead_positive", wires_r.wp(), (.85, .06, .06), "12 AWG silicone lead (red) battery to ESC", 8.0, "approx"),
            ("lead_negative", wires_k.wp(), (.07, .07, .08), "12 AWG silicone lead (black) battery to ESC", 8.0, "approx"),
            ("lead_solder_joints", bare.wp(), (.78, .78, .80), "Solder joints on ESC battery pads", 0.0, "approx")]

# ------------------------------------------------------------------ printed Pi 5 cover (roof + side skirts, rear open for ports)
def pi_case(pi_holes, xf, soc, rear_x=-105.0):
    zr0, zr1 = 27.6, 28.8
    xin_f = xf + 0.6; xout_f = xin_f + 0.8
    yin, yout = 28.6, 29.4
    zb = 7.5
    xl = rear_x - 0.2
    L = xout_f - xl
    cxm = (xout_f + xl) / 2
    outer = W("XY").box(L, 2 * yout, zr1 - zb, centered=(True, True, False)).translate((cxm, 0, zb)).edges("|Z").fillet(2.0)
    inner = W("XY").box(L + 5 - 0.8 + 0.0, 2 * yin, zr0 - zb + 0.0, centered=(True, True, False)).translate((cxm - 2.5 - 0.4 + 0.0, 0, zb - 0.01))
    inner = W("XY").box(xin_f - xl + 4, 2 * yin, zr0 - zb, centered=(True, True, False)).translate(((xin_f + xl - 4) / 2, 0, zb - 0.01))
    case = outer.cut(inner)
    # roof cutouts: fan opening, GPIO slot, vent grid, lid screw holes
    cut = W("XY").circle(12.2).extrude(3).translate((soc[0], soc[1], zr0 - 0.5))
    cut = cut.union(W("XY").box(54, 8.4, 3, centered=(True, True, False)).translate((xf - 32.5, 24.5, zr0 - 0.5)))
    for (x, y) in pi_holes: cut = cut.union(W("XY").circle(1.45).extrude(3).translate((x, y, zr0 - 0.5)))
    for i in range(6):
        for j in range(5):
            x = xl + 10 + i * 5.2; y = -18 + j * 9.0
            if abs(x - soc[0]) < 18 and abs(y - soc[1]) < 18: continue
            cut = cut.union(W("XY").polygon(6, 4.2).extrude(3).translate((x, y, zr0 - 0.5)))
    # port windows in the -y wall (USB-C, 2x micro HDMI, 2x FPC) and the front cable slot
    for (xc, w) in ((xf - 11.2, 11.0), (xf - 26.0, 9.0), (xf - 39.5, 9.0), (xf - 55.0, 17.0), (xf - 69.0, 17.0)):
        cut = cut.union(W("XY").box(w, 3.5, 7.0, centered=(True, True, False)).translate((xc, -yout + 0.5, 11.0)))
    cut = cut.union(W("XY").box(3.0, 26.0, 8.0, centered=(True, True, False)).translate((xout_f - 0.4, 0, 11.0)))
    case = case.cut(cut)
    return [("pi_case_cover", case, (.96, .40, .06), "Pi 5 cover (printed, PETG) with fan opening, GPIO slot and port windows", None, "custom")]

def pi_standoffs_up(pi_holes, z_pcb_top=11.6, z_top=27.6):
    out = []
    for i, (x, y) in enumerate(pi_holes):
        b = cq.Workplane("XY").polygon(6, 5.0 / math.cos(math.radians(30))).extrude(z_top - z_pcb_top).translate((x, y, z_pcb_top))
        b = b.union(cq.Workplane("XY").circle(1.25).extrude(1.6).translate((x, y, 10.0)))
        out.append((f"standoff_pi_up_{i}", b))
    return out
