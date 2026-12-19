from ecommon import *
from params import *
import math
STACK_X_ = STACK_X

C = dict(
 mask=(.06, .06, .08), gold=(.84, .66, .26), copper=(.72, .42, .22), white=(.92, .92, .90),
 ic=(.05, .05, .06), silver=(.76, .77, .80), tan=(.62, .50, .34), res=(.08, .08, .09),
 pi_green=(.00, .42, .17), blue=(.10, .30, .78), black=(.10, .10, .11), steel=(.55, .56, .58),
 elec_can=(.14, .14, .17), red=(.80, .08, .06), yellow=(.95, .78, .10),
)

# ------------------------------------------------------------------ ESC (4-in-1, 36 x 36, 30.5 hole pattern)
def esc(stack_posts):
    z0, zt = 8.0, 9.6
    X = STACK_X_
    pcb = W("XY").box(36, 36, 1.6, centered=(True, True, False)).translate((X, 0, z0)).edges("|Z").fillet(2)
    cut = None
    for (x, y) in stack_posts:
        c = cq.Workplane("XY").circle(1.6).extrude(4).translate((x, y, z0 - 1)); cut = c if cut is None else cut.union(c)
    pcb = pcb.cut(cut)
    ic, silver, gold, cop, white, tan, res, cap_can = Grp(), Grp(), Grp(), Grp(), Grp(), Grp(), Grp(), Grp()
    bot_ic, bot_pass = Grp(), Grp()
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = X + sx * 7, sy * 8
            # 6 half-bridge MOSFETs per motor, 3.3 x 3.3 DFN, silver drain tab on top
            for i in range(3):
                for j in range(2):
                    fx, fy = cx + (i - 1) * 3.9, cy + (j - 0.5) * 4.2
                    ic.box(3.3, 3.3, 0.9, fx, fy, zt); silver.box(2.2, 1.6, 0.05, fx, fy + 0.5, zt + 0.9)
            # motor pads (3 per motor) + exposed copper runs
            for k, off in enumerate((-3.8, 0, 3.8)):
                px = cx + off; py = sy * 16.0
                gold.box(2.6, 3.4, 0.08, px, py, zt)
                cop.box(1.3, abs(py) - abs(cy) - 4.4, 0.06, px, (py + (cy + sy * 3.9)) / 2 - 0.0, zt)
            # underside: gate driver QFN-24 4x4 + 6 bootstrap/bypass MLCC
            bot_ic.box(4, 4, 0.8, cx, cy, z0 - 0.8)
            for i in range(3):
                bot_pass.box(1.6, 0.8, 0.45, cx - 3 + i * 3, cy - 4.4 * sy, z0 - 0.45)
                bot_pass.box(1.6, 0.8, 0.45, cx - 3 + i * 3, cy + 4.4 * sy, z0 - 0.45)
    # battery pads with polarity marks, shunt resistors, TVS
    for sy, lab in ((1, "+"), (-1, "-")):
        gold.box(4.0, 7.0, 0.08, X + 15, sy * 6, zt)
        cop.box(4.0, 2.0, 0.06, X + 11, sy * 2.2, zt)
        white.box(1.6, 0.25, 0.04, X + 17.2, sy * 11.0, zt); 
        if lab == "+": white.box(0.25, 1.6, 0.04, X + 17.2, sy * 11.0, zt)
    res.box(6.3, 3.2, 0.8, X + 9, 0, zt)           # 2512 current shunt
    # two electrolytic bulk caps (8 x 12 can with vent score)
    for cxx in (-7, 5):
        cap_can.cyl(8, 12, X + cxx, 0, zt)
        silver.cyl(7.2, 0.2, X + cxx, 0, zt + 12)
        white.box(7.0, 0.25, 0.05, X + cxx, 0, zt + 12.2); white.box(0.25, 7.0, 0.05, X + cxx, 0, zt + 12.2)
        white.box(1.4, 6.0, 0.04, X + cxx + 3.95, 0, zt + 5, 0)
    # JST-GH 8-pin signal header (rear) + gold pins
    ic.box(4.5, 12.2, 4.2, X - 15.5, 0, zt)
    for i in range(8): gold.box(0.45, 0.45, 0.6, X - 14.6, (i - 3.5) * 1.25, zt + 3.4)
    # MCU (bottom) + buck converter block (bottom) + crystal
    bot_ic.box(7, 7, 0.9, X, 0, z0 - 0.9); silver.box(3.2, 2.5, 0.7, X - 6, 0, z0 - 0.7)
    bot_ic.box(3.5, 3.5, 1.4, X + 8.5, 0, z0 - 1.4)       # 5 V buck inductor
    bot_ic.box(3.0, 1.7, 0.9, X + 8.5, 4.5, z0 - 0.9)
    # gold annular rings at the holes
    for (x, y) in stack_posts:
        g = ring(6.0, 3.2, 0.06, x, y, zt); gold.add(g)
    keep = [(X - 18, X + 18, -5, 5)] + [(X + sx * 7 - 6.5, X + sx * 7 + 6.5, sy * 8 - 5.6, sy * 8 + 5.6) for sx in (-1, 1) for sy in (-1, 1)]
    keep += [(X - 18, X - 13, -7, 7), (X + 12, X + 18, -11, 11)]
    keep += [(x - 3.6, x + 3.6, y - 3.6, y + 3.6) for (x, y) in stack_posts]
    keep += [(X + sx * 7 - 6, X + sx * 7 + 6, sy * 15 - 2.4, sy * 15 + 2.4) for sx in (-1, 1) for sy in (-1, 1)]
    scatter(res, tan, 55, X - 17, X + 17, -17, 17, zt, keep, 11)
    kb = [(x - 3.6, x + 3.6, y - 3.6, y + 3.6) for (x, y) in stack_posts] + [(X - 4.5, X + 4.5, -4.5, 4.5), (X + 5, X + 12, -3, 7)]
    scatter(bot_pass, bot_pass, 30, X - 17, X + 17, -17, 17, z0 - 0.45, kb, 12)
    out = [("esc_pcb", pcb, C["mask"], "4-in-1 ESC PCB (6S, 36 x 36, 30.5 pattern)", 22.0, "approx dims; verify vendor"),
           ("esc_mosfets_mcu", ic.wp(), C["ic"], "ESC power MOSFETs (24x DFN3.3) + header", 0.0, "approx"),
           ("esc_mosfet_tabs", silver.wp(), C["silver"], "ESC MOSFET tabs, crystals, cap tops", 0.0, "approx"),
           ("esc_gold_pads", gold.wp(), C["gold"], "ESC motor / battery solder pads + pins", 0.0, "approx"),
           ("esc_copper", cop.wp(), C["copper"], "ESC exposed copper runs", 0.0, "approx"),
           ("esc_silkscreen", white.wp(), C["white"], "ESC silkscreen and cap vent marks", 0.0, "approx"),
           ("esc_bulk_caps", cap_can.wp(), C["elec_can"], "ESC electrolytic bulk caps 8 x 12 (2x)", 4.0, "approx"),
           ("esc_passives_cap", tan.wp(), C["tan"], "ESC MLCC capacitors (top)", 0.0, "approx"),
           ("esc_passives_res", res.wp(), C["res"], "ESC resistors / shunt (top)", 0.0, "approx"),
           ("esc_underside_ics", bot_ic.wp(), C["ic"], "ESC MCU, gate drivers, buck (underside)", 2.0, "approx"),
           ("esc_underside_passives", bot_pass.wp(), C["tan"], "ESC passives (underside)", 0.0, "approx")]
    return out

# ------------------------------------------------------------------ Pixhawk 6C Mini: 2-part case + board inside
PX = dict(x0=STACK_X_, z0=29.0, L=53.3, Wd=39.0, H=16.2)
def _gh_width(n): return 1.25 * (n - 1) + 4.0

def pixhawk():
    x0, z0, L, Wd, H = PX["x0"], PX["z0"], PX["L"], PX["Wd"], PX["H"]
    wall, fl = 1.0, 1.2
    seam = z0 + 8.2
    outer = W("XY").box(L, Wd, H, centered=(True, True, False)).translate((x0, 0, z0)).edges("|Z").fillet(2.5)
    outer = outer.faces(">Z").edges().fillet(1.2)
    cav = W("XY").box(L - 2 * wall, Wd - 2 * wall, H - 2 * fl, centered=(True, True, False)).translate((x0, 0, z0 + fl)).edges("|Z").fillet(1.5)
    shell = outer.cut(cav)
    # connector layout (JST-GH on board edge, flush with case faces), z on top of the PCB
    zb, zt_b = z0 + 2.0, z0 + 3.2             # PCB bottom/top
    conns = []
    def row(side, spec, start):
        x = start
        for name, n in spec:
            w = _gh_width(n); conns.append((name, n, x + w / 2, side * (Wd / 2 - 1.9), w, side)); x += w + 1.0
    row(+1, [("GPS1", 10), ("GPS2", 6), ("TELEM1", 6), ("TELEM2", 6)], x0 - 24.4)
    row(-1, [("POWER1", 6), ("CAN1", 4), ("CAN2", 4), ("I2C", 4)], x0 - 24.4)
    chz0, chz1 = zt_b, zt_b + 4.3
    win = None
    for (nm, n, cx, cy, w, side) in conns:
        wbox = W("XY").box(w + 0.3, 3.0, chz1 - chz0 + 0.3, centered=(True, True, False)).translate((cx, side * (Wd / 2 - 0.5), chz0 - 0.1))
        win = wbox if win is None else win.union(wbox)
    # USB-C window on +x end, PWM header window on -x end
    usbw = W("XY").box(3.0, 9.4, 3.4, centered=(True, True, False)).translate((x0 + L / 2 - 0.5, 0, zt_b - 0.1))
    pwmw = W("XY").box(3.0, 21.2, 8.6, centered=(True, True, False)).translate((x0 - L / 2 + 0.5, 0, zt_b - 0.1))
    win = win.union(usbw).union(pwmw)
    shell = shell.cut(win)
    # LED/label recess on the lid
    label_cut = W("XY").box(40, 28, 0.4, centered=(True, True, False)).translate((x0 - 1, 0, z0 + H - 0.4))
    shell = shell.cut(label_cut)
    bot = shell.intersect(W("XY").box(L + 2, Wd + 2, seam - z0, centered=(True, True, False)).translate((x0, 0, z0)))
    top = shell.intersect(W("XY").box(L + 2, Wd + 2, z0 + H - seam, centered=(True, True, False)).translate((x0, 0, seam)))
    # corner posts and four screw bosses
    for sx in (-1, 1):
        for sy in (-1, 1):
            bot = bot.union(W("XY").circle(2.4).extrude(zb - (z0 + fl)).translate((x0 + sx * 21.5, sy * 15.0, z0 + fl)))
    # ----- board
    pcb = W("XY").box(50.6, 36.4, 1.2, centered=(True, True, False)).translate((x0, 0, zb)).edges("|Z").fillet(1.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            pcb = pcb.cut(W("XY").circle(1.1).extrude(3).translate((x0 + sx * 21.5, sy * 15.0, zb - 1)))
    ic, silver, gold, white, tan, res, hous = Grp(), Grp(), Grp(), Grp(), Grp(), Grp(), Grp()
    zc = zt_b
    ic.box(14, 14, 1.3, x0 + 4, 0, zc)                       # STM32H743 TFBGA240
    white.box(2.0, 2.0, 0.04, x0 - 2.3, 5.8, zc + 1.3)        # pin-1 dot marker stand-in
    for (dx, dy, l, w, h) in [(-14, 9, 3, 3, 0.9), (-14, -9, 3, 3, 0.9), (-9, -12, 4.5, 3, 1.0), (-10, 12, 5, 3, 1.0),
                              (16, 12, 4.9, 3.9, 1.5), (16, -12, 5, 5, 1.2), (-16, 0, 3.5, 3, 1.0), (22, 6, 3.0, 3.0, 0.9)]:
        ic.box(l, w, h, x0 + dx, dy, zc)
    silver.box(3.2, 2.5, 0.8, x0 - 4, -8, zc); silver.box(3.2, 2.5, 0.8, x0 + 18, -3, zc)
    silver.box(5.5, 4.0, 1.5, x0 + 13, -14.5, zc)            # buzzer-less test can / ESD shield
    gold.box(4, 4, 0.05, x0 - 19, 11, zc)
    for i in range(6): gold.box(0.8, 0.8, 0.05, x0 - 20 + i * 1.6, -13.5, zc)   # debug pads
    kb = [(x0 + 4 - 7.6, x0 + 4 + 7.6, -7.6, 7.6)] + [(cx - w / 2 - 0.5, cx + w / 2 + 0.5, (Wd / 2 - 5.5) * side - 3 if side > 0 else -(Wd / 2), (Wd / 2) if side > 0 else -(Wd / 2 - 5.5) + 3) for (nm, n, cx, cy, w, side) in conns]
    kb += [(x0 - 24.5, x0 - 17, -11, 11), (x0 + 22, x0 + 26, -5, 5)]
    kb += [(x0 + sx * 21.5 - 2.6, x0 + sx * 21.5 + 2.6, sy * 15 - 2.6, sy * 15 + 2.6) for sx in (-1, 1) for sy in (-1, 1)]
    kb += [(x0 - 19 - 2.4, x0 - 19 + 2.4, 11 - 2.4, 11 + 2.4), (x0 - 21, x0 - 9, -14.5, -12.5)]
    kb += [(x0 - 14 - 2.2, x0 - 14 + 2.2, 9 - 2.2, 9 + 2.2), (x0 - 14 - 2.2, x0 - 14 + 2.2, -9 - 2.2, -9 + 2.2), (x0 - 9 - 3, x0 - 9 + 3, -12 - 2.2, -12 + 2.2), (x0 - 10 - 3.4, x0 - 10 + 3.4, 12 - 2.2, 12 + 2.2)]
    kb += [(x0 + 16 - 3.2, x0 + 16 + 3.2, 12 - 2.8, 12 + 2.8), (x0 + 16 - 3.4, x0 + 16 + 3.4, -12 - 3.4, -12 + 3.4), (x0 - 16 - 2.4, x0 - 16 + 2.4, -2.2, 2.2), (x0 + 22 - 2.2, x0 + 22 + 2.2, 6 - 2.2, 6 + 2.2)]
    kb += [(x0 - 4 - 2.2, x0 - 4 + 2.2, -8 - 1.9, -8 + 1.9), (x0 + 18 - 2.2, x0 + 18 + 2.2, -3 - 1.9, -3 + 1.9), (x0 + 13 - 3.1, x0 + 13 + 3.1, -14.5 - 2.4, -14.5 + 2.4)]
    scatter(res, tan, 90, x0 - 24.5, x0 + 24.5, -17.5, 17.5, zc, kb, 21)
    # connector housings (black) + gold pins
    for (nm, n, cx, cy, w, side) in conns:
        hous.box(w, 3.8, chz1 - chz0, cx, side * (Wd / 2 - 0.5 - 1.9 - 0.0) , chz0)
        for i in range(n): gold.box(0.4, 0.4, 0.5, cx + (i - (n - 1) / 2) * 1.25, side * (Wd / 2 - 3.1), chz1)
        white.box(w - 3.0, 0.9, 0.04, cx, side * (Wd / 2 - 4.5), zc)       # port label stripe
    usb = Grp(); 
    usb.add(ring(1.0, 0.0, 0.01, 0, 0, 0)) if False else None
    usbsh = W("XY").box(7.4, 8.9, 3.2, centered=(True, True, False)).translate((x0 + L / 2 - 4.0, 0, zt_b)).cut(
        W("XY").box(7.8, 7.6, 2.0, centered=(True, True, False)).translate((x0 + L / 2 - 3.7 + 0.8, 0, zt_b + 0.6)))
    silver.add(usbsh); hous.box(5.0, 6.0, 0.7, x0 + L / 2 - 6.2, 0, zt_b + 1.05)
    # PWM header: 8 x 3 pins (2.54 pitch) inside the -x window
    hous.box(7.6, 20.4, 2.5, x0 - L / 2 + 5.0, 0, zt_b)
    for i in range(8):
        for j in range(3): gold.box(0.64, 0.64, 6.0, x0 - L / 2 + 3.0 + j * 2.54, (i - 3.5) * 2.54, zt_b + 0.5)
    # label plate
    lab = Grp(); lab.box(40, 28, 0.35, x0 - 1, 0, z0 + H - 0.4)
    stripe = Grp(); stripe.box(40, 5.0, 0.05, x0 - 1, 0, z0 + H - 0.05); stripe.box(14, 1.2, 0.05, x0 + 12, -8, z0 + H - 0.05)
    led = Grp()
    for i, c in enumerate(((0.1, 0.9, 0.2), (0.9, 0.1, 0.1), (0.1, 0.2, 0.95))): pass
    parts = [("pixhawk_case_bottom", bot, (.11, .11, .13), "Holybro Pixhawk 6C Mini case, lower half", 8.0, "datasheet:53.3x39x16.2, 39.2 g"),
             ("pixhawk_case_top", top, (.12, .12, .14), "Holybro Pixhawk 6C Mini case, upper half", 8.0, "datasheet:53.3x39x16.2, 39.2 g"),
             ("pixhawk_label", lab.wp(), (.93, .93, .92), "Pixhawk 6C Mini label", 0.0, "approx"),
             ("pixhawk_label_marks", stripe.wp(), (.92, .38, .06), "Pixhawk label accent stripe", 0.0, "approx"),
             ("pixhawk_pcb", pcb, (.05, .06, .20), "Pixhawk 6C Mini main board (dark blue, inside case)", 23.2, "approx internal layout"),
             ("pixhawk_ics", ic.wp(), C["ic"], "STM32H743 MCU, IMUs, baro, FRAM, regulators", 0.0, "approx"),
             ("pixhawk_ic_metal", silver.wp(), C["silver"], "Crystals, USB-C shell, ESD can", 0.0, "approx"),
             ("pixhawk_gold", gold.wp(), C["gold"], "Pads, connector pins, PWM pins", 0.0, "approx"),
             ("pixhawk_connectors", hous.wp(), C["black"], "JST-GH connectors (POWER1, TELEM1/2, GPS1/2, CAN1/2, I2C) + PWM header", 0.0, "Holybro ports page (types/pin counts); positions approx"),
             ("pixhawk_silk", white.wp(), C["white"], "Pixhawk board silkscreen", 0.0, "approx"),
             ("pixhawk_passives_res", res.wp(), C["res"], "Pixhawk resistors", 0.0, "approx"),
             ("pixhawk_passives_cap", tan.wp(), C["tan"], "Pixhawk MLCC capacitors", 0.0, "approx")]
    return parts, conns

# ------------------------------------------------------------------ Raspberry Pi 5 (board 85 x 56, holes 58 x 49, front edge x_f)
def pi5(pi_holes, xf):
    z0, zt = 10.0, 11.6
    cx = xf - 42.5
    pcb = W("XY").box(85, 56, 1.6, centered=(True, True, False)).translate((cx, 0, z0)).edges("|Z").fillet(3)
    cut = None
    for (x, y) in pi_holes:
        c = cq.Workplane("XY").circle(1.35).extrude(4).translate((x, y, z0 - 1)); cut = c if cut is None else cut.union(c)
    pcb = pcb.cut(cut)
    ic, silver, gold, blue, black, white, tan, res, cop = [Grp() for _ in range(9)]
    D = lambda d: xf - d
    # --- rear: 2x USB stack (USB2 black, USB3 blue) and RJ45, openings cut, tongues added
    def stack(yc, w, depth, h, tongue_col, n_ports=2):
        xc = cx - 42.5 + depth / 2 - 2.0
        sh = W("XY").box(depth, w, h, centered=(True, True, False)).translate((xc, yc, zt))
        for k in range(n_ports):
            zz = zt + 1.0 + k * (h / 2 - 0.2)
            sh = sh.cut(W("XY").box(depth - 1.2, w - 1.4, 5.6, centered=(True, True, False)).translate((xc - 1.0 + 0.0, yc, zz)))
        silver.add(sh)
        for k in range(n_ports):
            zz = zt + 1.0 + k * (h / 2 - 0.2)
            tongue_col.box(depth - 3.0, w - 3.6, 1.6, xc + 0.8, yc, zz + 2.0)
        return xc
    stack(21.0, 13.1, 17.5, 15.6, black); stack(6.5, 13.1, 17.5, 15.6, blue)
    # RJ45
    ex = cx - 42.5 + 21.2 / 2 - 2.0
    rj = W("XY").box(21.2, 16.0, 13.5, centered=(True, True, False)).translate((ex, -12.0, zt)).cut(
        W("XY").box(19.0, 12.8, 10.5, centered=(True, True, False)).translate((ex - 1.6, -12.0, zt + 1.4)))
    silver.add(rj)
    for i in range(8): gold.box(0.4, 0.4, 3.0, ex + 4.0, -12.0 + (i - 3.5) * 1.02, zt + 4.0)
    black.box(10.0, 12.0, 3.2, ex + 4.0, -12.0, zt + 1.4)
    # --- bottom edge: USB-C, micro-HDMI x2, CSI/DSI x2 (flip-lock FPC)
    uc = W("XY").box(9.0, 7.3, 3.2, centered=(True, True, False)).translate((D(11.2), -29.2 + 3.65, zt)).cut(
        W("XY").box(8.2, 3.0, 2.4, centered=(True, True, False)).translate((D(11.2), -29.2 + 0.9, zt + 0.4)))
    silver.add(uc); black.box(6.0, 5.0, 0.8, D(11.2), -29.2 + 4.4, zt + 1.2)
    for d in (26.0, 39.5):
        hd = W("XY").box(7.0, 6.5, 3.2, centered=(True, True, False)).translate((D(d), -28.5 + 3.25, zt)).cut(
            W("XY").box(5.8, 3.0, 2.0, centered=(True, True, False)).translate((D(d), -28.5 + 0.9, zt + 0.6)))
        silver.add(hd)
    for yc in (-10.5, 10.5):                                   # 2 x 22-pin CSI/DSI FPC, cable exits forward
        black.box(3.8, 15.0, 2.4, xf - 2.4, yc, zt); white.box(1.4, 13.5, 0.6, xf - 2.0, yc, zt + 2.4)
        for i in range(22): gold.box(0.8, 0.25, 0.06, xf - 3.6, yc + (i - 10.5) * 0.5, zt + 2.4)
    # --- GPIO 2x20 header on +y edge
    black.box(50.8, 5.08, 2.5, xf - 32.5, 24.5, zt)
    for i in range(20):
        for j in range(2): gold.box(0.64, 0.64, 8.5, xf - 32.5 - 24.13 + i * 2.54, 24.5 + (j - 0.5) * 2.54, zt + 0.0)
    for i in range(20):
        for j in range(2): pass
    # PoE header 2x2 + RTC / fan / UART connectors + power button + PCIe FFC
    black.box(5.1, 5.1, 2.5, D(56), 11.0, zt)
    for a in range(2):
        for b in range(2): gold.box(0.64, 0.64, 5.0, D(56) - 1.27 + a * 2.54, 11.0 - 1.27 + b * 2.54, zt + 0.0)
    black.box(3.2, 6.0, 3.4, D(74), 24.5 - 7, zt)              # RTC battery JST-SH
    black.box(6.5, 3.0, 3.4, D(24), 20.0, zt)                   # fan JST-SH 4p
    black.box(5.0, 3.0, 2.2, D(62), -16.5, zt)                  # UART debug
    silver.box(3.8, 3.4, 1.6, D(18), -22.0, zt); black.box(2.0, 2.0, 0.6, D(18), -22.0, zt + 1.6)   # power button
    black.box(17.0, 3.2, 3.3, D(35), 14.0, zt); white.box(15.5, 1.1, 0.5, D(35), 14.0, zt + 3.3)   # PCIe FFC
    # --- silicon: SoC under cooler, RAM, RP1, PMIC, WiFi shield can, SPI flash
    sx0 = D(35)
    silver.box(15.0, 15.0, 1.2, sx0, 2.0, zt)
    ic.box(11.0, 11.0, 1.0, sx0 + 13.0 + 0, 2.0, zt)              # LPDDR4X (visible beside the SoC, under cooler skirt)
    ic.box(17.0, 17.0, 1.1, D(8) - 0.0 - 40 + 8 - 8 + 0, -8.0 + 14.0, zt) if False else None
    ic.box(17.0, 17.0, 1.1, D(57), -3.5, zt)                      # RP1 southbridge
    ic.box(6.0, 6.0, 0.9, D(48), -17.5, zt)                       # PMIC
    silver.box(13.0, 14.0, 1.6, D(14), 5.0, zt)                   # Cypress/Infineon WiFi/BT shield can
    ic.box(5.0, 4.0, 1.0, D(62), 16.0, zt)                        # EEPROM/flash
    silver.box(3.2, 2.5, 0.8, D(30), -10, zt); silver.box(3.2, 2.5, 0.8, D(62), 7.0, zt)
    # underside microSD slot
    sd = W("XY").box(15.0, 12.0, 1.9, centered=(True, True, False)).translate((D(8.5), 0, z0 - 1.9)).cut(
        W("XY").box(14.0, 11.0, 1.1, centered=(True, True, False)).translate((D(8.5) - 1.0, 0, z0 - 1.4)))
    silver.add(sd)
    gold.box(10, 9, 0.05, D(7.5), 0, z0 - 1.4 + 0.0) if False else None
    kb = [(xf - 85, xf - 85 + 22, -28, 28), (sx0 - 8.5, sx0 + 19.5, -8, 12), (D(35) - 9.2, D(35) + 9.2, 12, 16),
          (xf - 32.5 - 26, xf - 32.5 + 26, 21, 28), (D(57) - 9, D(57) + 9, -12.5, 5), (D(48) - 3.5, D(48) + 3.5, -21, -14),
          (D(14) - 7, D(14) + 7, -2.5, 12.5), (D(11.2) - 5, D(11.2) + 5, -28, -20), (D(26) - 4, D(26) + 4, -28, -20), (D(39.5) - 4, D(39.5) + 4, -28, -20),
          (xf - 5, xf, -19, 19), (D(24) - 4, D(24) + 4, 18, 22), (D(74) - 2, D(74) + 2, 16, 29),
          (D(62) - 3, D(62) + 3, -18.5, -14.5), (D(18) - 3, D(18) + 3, -24, -20), (D(62) - 3, D(62) + 3, 13.5, 18.5), (D(56) - 3.5, D(56) + 3.5, 7, 15),
          (D(30) - 2.2, D(30) + 2.2, -11.5, -8.5), (D(62) - 2.2, D(62) + 2.2, 5.5, 8.5)]
    kb += [(x - 3, x + 3, y - 3, y + 3) for (x, y) in pi_holes]
    scatter(res, tan, 140, cx - 40, cx + 41, -26.5, 26.5, zt, kb, 31)
    # --- active cooler: base, finned heatsink, blower fan with hub and blades, plastic frame
    ck = Grp(); cx0, cy0 = sx0, 2.0
    cz = zt + 1.2
    base = W("XY").box(32, 32, 2.0, centered=(True, True, False)).translate((cx0, cy0, cz))
    fins = W("XY").box(28, 28, 7.0, centered=(True, True, False)).translate((cx0, cy0, cz + 2.0))
    for k in range(-5, 6):
        fins = fins.cut(W("XY").box(28.2, 1.4, 6.2, centered=(True, True, False)).translate((cx0, cy0 + k * 2.4, cz + 2.8)))
    fan = Grp(); fz = cz + 9.0
    frame = W("XY").box(28, 28, 3.6, centered=(True, True, False)).translate((cx0, cy0, fz)).cut(
        W("XY").circle(12.5).extrude(3.6).translate((cx0, cy0, fz)))
    fan.add(frame); fan.cyl(10.5, 3.0, cx0, cy0, fz + 0.3)
    bl = Grp()
    for k in range(9):
        a = k * 40
        blade = W("XY").box(8.0, 1.0, 2.4, centered=(True, True, False)).translate((9.0, 0, 0)).rotate((0, 0, 0), (0, 0, 1), a).translate((cx0, cy0, fz + 0.6))
        bl.add(blade)
    pins = Grp()
    for sx_ in (-1, 1):
        for sy_ in (-1, 1): pins.box(3.0, 3.0, 3.0, cx0 + sx_ * 14.5, cy0 + sy_ * 14.5, cz - 1.0)
    parts = [("pi5_pcb", pcb, C["pi_green"], "Raspberry Pi 5 4GB (PCB)", 40.0, "standard 85x56, holes 58x49 (3.5 mm from front edge)"),
             ("pi5_silicon", ic.wp(), C["ic"], "BCM2712 support, LPDDR4X, RP1, PMIC, flash", 0.0, "approx"),
             ("pi5_metal", silver.wp(), C["silver"], "Pi 5 USB/Ethernet/HDMI/USB-C shells, SoC lid, WiFi can, microSD", 0.0, "approx"),
             ("pi5_usb3_inserts", blue.wp(), C["blue"], "USB 3 tongues (blue)", 0.0, "approx"),
             ("pi5_black_plastics", black.wp(), C["black"], "Pi 5 GPIO housing, FPC/JST connectors, USB2 tongues", 0.0, "approx"),
             ("pi5_gold", gold.wp(), C["gold"], "Pi 5 GPIO pins, RJ45 contacts, FPC contacts", 0.0, "approx"),
             ("pi5_fpc_latches", white.wp(), C["white"], "Pi 5 FPC latches", 0.0, "approx"),
             ("pi5_passives_res", res.wp(), C["res"], "Pi 5 resistors", 0.0, "approx"),
             ("pi5_passives_cap", tan.wp(), C["tan"], "Pi 5 MLCC capacitors", 0.0, "approx"),
             ("pi5_cooler_base", base, C["silver"], "Pi 5 active cooler baseplate", 3.0, "approx"),
             ("pi5_cooler_fins", fins, (.55, .57, .60), "Pi 5 active cooler heatsink fins", 5.0, "approx"),
             ("pi5_cooler_pins", pins.wp(), (.10, .10, .11), "Pi 5 active cooler push pins", 0.0, "approx"),
             ("pi5_fan_frame", fan.wp(), (.07, .07, .08), "Pi 5 cooler blower frame + hub", 2.0, "approx"),
             ("pi5_fan_blades", bl.wp(), (.20, .22, .25), "Pi 5 cooler fan blades", 0.0, "approx")]
    return parts, dict(cx=cx, xf=xf, soc=(cx0, cy0), cooler_top=fz + 3.6)
