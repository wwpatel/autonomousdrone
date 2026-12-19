import math
import cadquery as cq
from cadquery import Workplane as W
from params import *

def box(l, w, h, x=0, y=0, z=0):
    return W("XY").box(l, w, h, centered=(True, True, False)).translate((x, y, z))

def cyl(d, h, x=0, y=0, z=0):
    return W("XY").circle(d / 2).extrude(h).translate((x, y, z))

def hexpost(h, x, y, z, af=5.0):
    return W("XY").polygon(6, af / math.cos(math.radians(30))).extrude(h).translate((x, y, z))

def try_fillet(wp, sel, r):
    try:
        return wp.edges(sel).fillet(r)
    except Exception:
        return wp

def holes(wp, pts, d, z0, depth):
    """cut round holes through solid at XY pts"""
    cutter = None
    for (x, y) in pts:
        c = cyl(d, depth, x, y, z0)
        cutter = c if cutter is None else cutter.union(c)
    return wp.cut(cutter)

def slot(l, w, depth, x, y, z0, ang=0):
    s = W("XY").slot2D(l, w, ang).extrude(depth).translate((x, y, z0))
    return s

# ------------------------------------------------------------------ hole maps
OUTER_POSTS = [(-45, 33), (-45, -33)]
CARRIER_POSTS = [(STACK_X + sx * 30, sy * 22) for sx in (-1, 1) for sy in (-1, 1)]
STACK_POSTS = [(STACK_X + sx * STACK_PAT / 2, sy * STACK_PAT / 2) for sx in (-1, 1) for sy in (-1, 1)]
PI_C = (-52.5, 0.0)
PI_HOLES = [(PI_C[0] + sx * 29, sy * 24.5) for sx in (-1, 1) for sy in (-1, 1)]
HOOK_HOLES = [(sx * 10, sy * 25) for sx in (-1, 1) for sy in (-1, 1)]
FLOW_X = 62.0
FLOW_HOLES = [(FLOW_X, -10), (FLOW_X, 10)]
BULK_X = 98.0
BULK_HOLES_B = [(BULK_X - 7, -10), (BULK_X - 7, 10)]
LEG_T = 0.50

def arm_geom(sx, sy):
    root = (sx * 70.0, sy * 26.0)
    tip = (sx * MX, sy * MX)
    dx, dy = tip[0] - root[0], tip[1] - root[1]
    L = math.hypot(dx, dy)
    d = (dx / L, dy / L)
    n = (-d[1], d[0])
    return root, tip, d, n, L

def leg_pos(sx, sy):
    root, tip, d, n, L = arm_geom(sx, sy)
    return (root[0] + LEG_T * (tip[0] - root[0]), root[1] + LEG_T * (tip[1] - root[1]))

# ------------------------------------------------------------------ carbon frame
def bottom_plate():
    pts = [(-100, -26), (-86, -38), (86, -38), (100, -26), (100, 26), (86, 38), (-86, 38), (-100, 26)]
    plate = W("XY").polyline(pts).close().extrude(T_BOT)
    for sx in (1, -1):
        for sy in (1, -1):
            root, tip, d, n, L = arm_geom(sx, sy)
            poly = [(root[0] + n[0] * 20, root[1] + n[1] * 20), (tip[0] + n[0] * 12, tip[1] + n[1] * 12),
                    (tip[0] - n[0] * 12, tip[1] - n[1] * 12), (root[0] - n[0] * 20, root[1] - n[1] * 20)]
            arm = W("XY").polyline(poly).close().extrude(T_BOT)
            pad = cyl(56, T_BOT, tip[0], tip[1], 0)
            plate = plate.union(arm).union(pad)
    plate = try_fillet(plate, "|Z", 2.0)
    h3 = OUTER_POSTS + STACK_POSTS + HOOK_HOLES + FLOW_HOLES + BULK_HOLES_B
    plate = holes(plate, h3, 3.2, -1, T_BOT + 2)
    plate = holes(plate, PI_HOLES, 2.7, -1, T_BOT + 2)
    for sx in (1, -1):
        for sy in (1, -1):
            root, tip, d, n, L = arm_geom(sx, sy)
            # motor mount: 4x M3 + center relief + 2 guard tab holes
            mh = [(tip[0] + a * MOTOR_PATTERN / 2, tip[1] + b * MOTOR_PATTERN / 2) for a in (-1, 1) for b in (-1, 1)]
            plate = holes(plate, mh, 3.2, -1, T_BOT + 2)
            plate = plate.cut(cyl(12, T_BOT + 2, tip[0], tip[1], -1))
            plate = holes(plate, [(tip[0] + 22, tip[1]), (tip[0] - 22, tip[1])], 3.2, -1, T_BOT + 2)
            # leg holes
            lp = leg_pos(sx, sy)
            plate = holes(plate, [(lp[0] + n[0] * 8, lp[1] + n[1] * 8), (lp[0] - n[0] * 8, lp[1] - n[1] * 8)], 3.2, -1, T_BOT + 2)
            # lightening slot along the arm
            mid = (root[0] + 0.62 * (tip[0] - root[0]), root[1] + 0.62 * (tip[1] - root[1]))
            ang = math.degrees(math.atan2(d[1], d[0]))
            slotlen = L * 0.28
            plate = plate.cut(slot(slotlen, 7, T_BOT + 2, mid[0], mid[1], -1, ang))
    plate = plate.cut(W("XY").rect(26, 14).extrude(T_BOT + 2).translate((4, 0, -1)).edges("|Z").fillet(3)) if False else plate
    return plate

def top_plate():
    pts = [(-100, -30), (-88, -42), (88, -42), (100, -30), (100, 30), (88, 42), (-88, 42), (-100, 30)]
    plate = W("XY").polyline(pts).close().extrude(T_TOP).translate((0, 0, Z_TOP))
    plate = try_fillet(plate, "|Z", 2.0)
    hp = OUTER_POSTS + CARRIER_POSTS + [(-85 + 9, 20 + 9), (-85 - 9, 20 - 9)] + BULK_HOLES_B
    plate = holes(plate, hp, 3.2, Z_TOP - 1, T_TOP + 2)
    for x in (-28, 28):
        for y in (-38.5, 38.5):
            plate = plate.cut(slot(22, 3.4, T_TOP + 2, x, y, Z_TOP - 1, 0))
    plate = plate.cut(W("XY").rect(44, 16).extrude(T_TOP + 2).translate((-52, 0, Z_TOP - 1)).edges("|Z").fillet(4))
    plate = plate.cut(W("XY").rect(30, 18).extrude(T_TOP + 2).translate((36, 0, Z_TOP - 1)).edges("|Z").fillet(4))
    plate = plate.cut(W("XY").rect(8, 16).extrude(T_TOP + 2).translate((81, 0, Z_TOP - 1)).edges("|Z").fillet(2.5))   # battery lead pass-through
    return plate

# ------------------------------------------------------------------ hardware
def standoffs():
    out = {}
    for i, (x, y) in enumerate(OUTER_POSTS):
        out[f"standoff_outer_{i}"] = hexpost(Z_TOP - Z_BOT_TOP, x, y, Z_BOT_TOP)
    for i, (x, y) in enumerate(STACK_POSTS):
        out[f"standoff_stack_a_{i}"] = hexpost(4.0, x, y, Z_BOT_TOP)
        out[f"standoff_stack_b_{i}"] = hexpost(26 - 9.7, x, y, 9.7)
    for i, (x, y) in enumerate(CARRIER_POSTS):
        out[f"standoff_carrier_up_{i}"] = hexpost(Z_TOP - 29, x, y, 29)
    return out

def screw(d, length, x, y, z_head_top, head_h=None, head_d=None):
    """socket cap screw pointing down from z_head_top (head on top)"""
    head_h = head_h or d
    head_d = head_d or d * 1.75
    head = cyl(head_d, head_h, x, y, z_head_top - head_h)
    shank = cyl(d, length, x, y, z_head_top - head_h - length)
    s = head.union(shank)
    try:
        s = s.cut(W("XY").polygon(6, d * 0.9).extrude(head_h * 0.6).translate((x, y, z_head_top - head_h * 0.6)))
    except Exception:
        pass
    return s

def screw_up(d, length, x, y, z_head_bottom, head_h=None, head_d=None):
    """cap screw from below, head under z_head_bottom, shank going up"""
    head_h = head_h or d
    head_d = head_d or d * 1.75
    head = cyl(head_d, head_h, x, y, z_head_bottom - head_h)
    shank = cyl(d, length, x, y, z_head_bottom)
    s = head.union(shank)
    try:
        s = s.cut(W("XY").polygon(6, d * 0.9).extrude(head_h * 0.6).translate((x, y, z_head_bottom - head_h)))
    except Exception:
        pass
    return s

# ------------------------------------------------------------------ propulsion
def motor():
    """iFlight XING 2806.5 style: 35.06 dia x 21.3 tall, 5 mm shaft with M5 thread, 4 mounting holes"""
    H = MOTOR_H
    base = cyl(26, 5.0, 0, 0, 0)                                    # stator base / mount flange
    base = base.union(cyl(30, 1.2, 0, 0, 0))
    bell = cyl(MOTOR_D, H - 5.0, 0, 0, 5.0)                         # rotating bell
    bell = bell.faces(">Z").edges().fillet(1.5)
    # vent windows around the bell
    for k in range(12):
        a = k * 30
        v = W("XY").slot2D(6.5, 3.2, 0).extrude(7).translate((MOTOR_D / 2 - 1.2, 0, 7.5)).rotate((0, 0, 0), (0, 0, 1), a)
        bell = bell.cut(v)
    bell = bell.union(cyl(14, 1.0, 0, 0, H))                        # top boss
    shaft = cyl(5, H + 9, 0, 0, 0)
    thread = cyl(5, 8, 0, 0, H + 1).faces(">Z").chamfer(0.6)
    return base, bell, shaft.union(thread)

def prop_blade():
    """one blade of a 7040 3-blade prop, lofted airfoil-like sections with twist, root at r=8"""
    stations = [(8, 14, 2.6, 34), (25, 18, 2.2, 28), (45, 20, 1.8, 22), (65, 18, 1.4, 17), (84, 11, 1.0, 13), (PROP_R, 3.0, 0.6, 12)]
    wires = []
    for r, chord, thick, pitch in stations:
        e = W("YZ").workplane(offset=r).ellipse(chord / 2, thick / 2).val()
        e = e.rotate((r, 0, 0), (r + 1, 0, 0), pitch)
        wires.append(e)
    solid = cq.Solid.makeLoft(wires, True)
    return W("XY").add(solid)

def propeller(ccw=True):
    hub = cyl(16, 8.0, 0, 0, 0).faces(">Z").edges().fillet(2.0)
    hub = hub.cut(cyl(5.2, 9, 0, 0, -0.5))
    blade = prop_blade().translate((0, 0, 4.0))
    p = hub
    for k in range(3):
        p = p.union(blade.rotate((0, 0, 0), (0, 0, 1), k * 120))
    if not ccw:
        p = p.mirror("XZ")
    nut = cyl(9.5, 4.5, 0, 0, 8.0)
    nut = nut.union(cyl(5.2, 0.1, 0, 0, 0)) if False else nut
    nut = nut.edges("%CIRCLE").fillet(0.5) if False else nut
    return p, nut

def prop_guard(sx, sy):
    """printed guard around one motor: lower hub collar, 3 spokes, 3 posts, upper ring at the prop plane"""
    root, tip, d, n, L = arm_geom(sx, sy)
    cx, cy = tip
    zr0, zr1 = Z_PROP + 1.2, Z_PROP + 10                 # ring z range
    R_in = PROP_R + 8.0
    ring = cyl(2 * (R_in + 4), zr1 - zr0, cx, cy, zr0).cut(cyl(2 * R_in, zr1 - zr0 + 2, cx, cy, zr0 - 1))
    ring = try_fillet(ring, "%CIRCLE", 1.2)
    hub = cyl(46, 8, cx, cy, Z_BOT_TOP).cut(cyl(MOTOR_D + 0.8, 10, cx, cy, Z_BOT_TOP - 1))
    # two clamp tabs that bolt through the arm
    for s in (1, -1):
        tab = box(10, 14, 3, cx + s * 17.5, cy, Z_BOT_TOP + 8 - 3)
        tab = tab.cut(cyl(3.4, 6, cx + s * 17.5, cy, Z_BOT_TOP + 4))
        hub = hub.union(tab)
    outward = math.atan2(sy, sx)
    g = hub.union(ring)
    for k in (0, 1, 2):
        a = outward + math.radians(120 * k if k else 0)
        a = outward + (0, math.radians(120), -math.radians(120))[k]
        r_in, r_out = 22.0, R_in + 2
        mx = cx + math.cos(a) * (r_in + r_out) / 2
        my = cy + math.sin(a) * (r_in + r_out) / 2
        spoke = W("XY").rect(r_out - r_in, 8).extrude(5).translate((0, 0, Z_BOT_TOP + 3)).rotate((0, 0, 0), (0, 0, 1), math.degrees(a)).translate((mx, my, 0))
        post = box(8, 10, zr1 - (Z_BOT_TOP + 3), 0, 0, Z_BOT_TOP + 3).rotate((0, 0, 0), (0, 0, 1), math.degrees(a)).translate((cx + math.cos(a) * (R_in + 0.0), cy + math.sin(a) * (R_in + 0.0), 0))
        g = g.union(spoke).union(post)
    return g

def leg(sx, sy):
    lp = leg_pos(sx, sy)
    root, tip, d, n, L = arm_geom(sx, sy)
    base = W("XY").rect(30, 22).extrude(3).translate((0, 0, -3)).rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(d[1], d[0]))).translate((lp[0], lp[1], 0))
    ox, oy = sx * 12, sy * 12
    col = (W("XY").workplane(offset=-3).center(lp[0], lp[1]).rect(18, 14)
           .workplane(offset=-70 + 3).center(ox, oy).circle(8).loft())
    col = col.rotate((lp[0], lp[1], 0), (lp[0], lp[1], 1), 0)
    foot = cyl(30, 6, lp[0] + ox, lp[1] + oy, -76)
    return base.union(col), foot

# ------------------------------------------------------------------ electronics
def esc():
    """30.5 x 30.5 4-in-1 ESC, 6S capable (generic 36 x 36 board)"""
    z = 8.0
    pcb = box(36, 36, 1.6, STACK_X, 0, z).edges("|Z").fillet(2)
    pcb = holes(pcb, STACK_POSTS, 3.2, z - 1, 4)
    parts = pcb
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts = parts.union(box(8, 8, 1.4, STACK_X + sx * 9, sy * 9, z - 1.4))   # MOSFET pads (underside)
    for i in range(4):
        parts = parts.union(box(6, 5, 1.6, STACK_X - 6 + i * 4, -13, z + 1.6))
        parts = parts.union(box(6, 5, 1.6, STACK_X - 6 + i * 4, 13, z + 1.6))
    cap = cyl(10, 13, STACK_X + 11, 0, z + 1.6)
    parts = parts.union(box(6, 20, 2.5, STACK_X - 16.5, 0, z + 1.6))               # signal header
    for i in range(4):
        parts = parts.union(box(7, 6, 0.8, STACK_X - 14 + i * 9, -17.5 - 3, z) if False else box(7, 3, 0.8, STACK_X - 13.5 + i * 9, -19.5, z + 0.8))
    return parts, cap

def fc_carrier():
    z = 26.0
    c = box(70, 50, 3, STACK_X, 0, z).edges("|Z").fillet(6)
    c = holes(c, STACK_POSTS + CARRIER_POSTS, 3.2, z - 1, 5)
    c = c.cut(W("XY").rect(30, 22).extrude(5).translate((STACK_X, 0, z - 1)).edges("|Z").fillet(5))
    # raised corner pads for the FC
    for sx in (-1, 1):
        for sy in (-1, 1):
            pass
    return c

def pixhawk():
    """Holybro Pixhawk 6C Mini, 53.3 x 39 x 16.2 mm (PX4 docs)"""
    x0 = STACK_X
    z = 29.0
    body = box(53.3, 39, 16.2, x0, 0, z).edges("|Z").fillet(2.5)
    body = body.faces(">Z").edges().fillet(1.2)
    lid = box(40, 28, 0.6, x0, 0, z + 16.2 - 0.3)
    # JST-GH connector row on the +Y long side, USB-C on the front
    conn = box(46, 4.5, 5.5, x0, 39 / 2 + 1.2, z + 3.5)
    conn2 = box(46, 4.5, 5.5, x0, -39 / 2 - 1.2, z + 3.5)
    usb = box(9, 4, 3.3, x0 + 53.3 / 2 + 1.0, 0, z + 5.0)
    return body, [conn, conn2, usb], lid

def pi5():
    """Raspberry Pi 5: 85 x 56 PCB, 58 x 49 hole pattern, 2.7 mm hole. Z of PCB bottom = 10"""
    z = 10.0
    cx, cy = PI_C
    pcb = box(85, 56, 1.6, cx, cy, z).edges("|Z").fillet(3)
    pcb = holes(pcb, PI_HOLES, 2.7, z - 1, 4)
    comps = []
    # USB / Ethernet stack at the rear short edge (-x end), as Pi 5 has them on one short edge
    comps.append(box(21, 16, 14, cx - 42.5 + 8.5, cy + 18.5 - 2, z + 1.6))       # 2x USB3 stack
    comps.append(box(21, 16, 14, cx - 42.5 + 8.5, cy - 0.5 - 8, z + 1.6))         # 2x USB2 stack
    comps.append(box(21, 16, 13.5, cx - 42.5 + 8.5, cy - 19, z + 1.6))            # RJ45
    # GPIO header along a long edge
    gpio = box(50.8, 5.1, 8.5, cx + 3.5, cy + 28 - 3.5, z + 1.6)
    comps.append(gpio)
    # USB-C power and 2x micro HDMI on the other short edge
    comps.append(box(9, 7.5, 3.3, cx + 42.5 - 5, cy - 11.2, z + 1.6))
    comps.append(box(7, 6.5, 3.2, cx + 42.5 - 4, cy + 2.5, z + 1.6))
    comps.append(box(7, 6.5, 3.2, cx + 42.5 - 4, cy + 15, z + 1.6))
    # SoC + RAM under an active cooler
    soc = box(14, 14, 1.2, cx - 6, cy + 2, z + 1.6)
    cooler = box(32, 32, 14, cx - 6, cy + 2, z + 2.8)
    cooler = cooler.faces(">Z").edges().fillet(1.0)
    fan = cyl(26, 0.6, cx - 6, cy + 2, z + 16.5)
    fins = None
    comps.append(soc)
    return pcb, comps, cooler, fan

def pi_standoffs():
    out = []
    for i, (x, y) in enumerate(PI_HOLES):
        out.append(hexpost(6.0, x, y, Z_BOT_TOP, af=5.0))
    return out

def gs_camera():
    """Raspberry Pi Global Shutter style camera on the front bulkhead, looking +X"""
    x = BULK_X + 1.5
    z = 25.0
    pcb = box(1.6, 25, 24, x + 2.6, 0, z - 12)
    pcb = pcb.translate((0, 0, 0)).rotate((0, 0, 0), (0, 0, 1), 0)
    ccd = box(8, 14, 14, x + 7.0, 0, z - 7)
    lens = W("YZ").circle(7).extrude(15).translate((x + 11, 0, z))
    glass = W("YZ").circle(5).extrude(0.5).translate((x + 26, 0, z))
    return pcb, ccd, lens, glass

def bulkhead():
    t = 3.0
    x = BULK_X
    core = box(t, 52, Z_TOP - Z_BOT_TOP, x, 0, Z_BOT_TOP)
    core = try_fillet(core, "|X", 1.5)
    core = core.cut(W("YZ").circle(7.6).extrude(t + 2).translate((x - 1, 0, 25)))
    lower = box(16, 40, 3, x - 5, 0, Z_BOT_TOP)
    upper = box(16, 40, 3, x - 5, 0, Z_TOP - 3)
    b = core.union(lower).union(upper)
    b = holes(b, BULK_HOLES_B, 3.2, Z_BOT_TOP - 1, 6)
    b = holes(b, [(BULK_X - 7, -18), (BULK_X - 7, 18)], 3.2, Z_TOP - 5, 6)
    # camera standoff bosses
    for yy in (-10.5, 10.5):
        b = b.union(W("YZ").circle(3.5).extrude(4).translate((x + t / 2, yy, 25 - 6)))
    return b

def gps_mast():
    base = box(26, 26, 3, -85, 20, Z_TOP + T_TOP)
    base = holes(base, [(-85 + 9, 20 + 9), (-85 - 9, 20 - 9)], 3.2, Z_TOP + T_TOP - 1, 6)
    tube = cyl(12, 62, -85, 20, Z_TOP + T_TOP + 3).cut(cyl(8, 60, -85, 20, Z_TOP + T_TOP + 5))
    tray = cyl(46, 3, -85, 20, Z_TOP + T_TOP + 65)
    return base.union(tube).union(tray)

def gps_unit():
    """Holybro M10 GPS patch module in a round housing (approx. 40 mm dia x 12 mm; verify vs Holybro dimension page)"""
    z = Z_TOP + T_TOP + 68
    body = cyl(40, 12, -85, 20, z).faces(">Z").edges().fillet(2.5)
    patch = box(25, 25, 2, -85, 20, z + 12)
    arrow = box(10, 2, 0.4, -85, 20, z + 14)
    return body, patch, arrow

def flow_bracket():
    b = box(24, 30, 3, FLOW_X, 0, -3)
    b = holes(b, FLOW_HOLES, 3.2, -4, 6)
    for yy in (-8, 8):
        b = b.union(box(24, 4, 8, FLOW_X, yy * 1.0 + 0, -3 - 8) if False else box(4, 4, 6, FLOW_X + 14, yy, -9))
    return b

def mtf01():
    """MicoAir MTF-01 optical flow + ToF, 29.3 x 17 x 15 mm, 4.5 g (Tindie/MicoAir spec). Lens faces down."""
    body = box(29.3, 17, 11, FLOW_X, 0, -3 - 11).edges("|Z").fillet(1.5)
    flow_lens = W("XY").circle(3.2).extrude(4).translate((FLOW_X - 6, 0, -3 - 11 - 3))
    tof = box(7, 8, 3, FLOW_X + 7, 0, -3 - 11 - 2)
    return body, flow_lens, tof

def power_module():
    """analog power module (PM06 style, approx 36 x 20 x 6)"""
    return box(20, 36, 6, 4, 0, Z_BOT_TOP).edges("|Z").fillet(1.5)

def battery():
    """6S1P 21700 pack: 134 x 72 x 23 flat on the top plate"""
    z0 = Z_TOP + T_TOP
    b = box(134, 72, 23, 0, 0, z0).edges("|Z").fillet(3)
    wrap = b
    label = box(70, 40, 0.4, 5, 0, z0 + 23)
    lead = cyl(5, 30, -67 - 15, -20, z0 + 8).rotate((-82, -20, z0 + 8), (-82, -19, z0 + 8), 90)
    return b, label

def straps():
    out = []
    z0 = Z_TOP - 1.2
    z1 = Z_TOP + T_TOP + 23 + 1.2
    for x in (-28, 28):
        outer = W("YZ").rect(80.4, z1 - z0).extrude(20).translate((x - 10, 0, (z0 + z1) / 2))
        inner = W("YZ").rect(78.0, z1 - z0 - 2.4).extrude(22).translate((x - 11, 0, (z0 + z1) / 2))
        out.append(outer.cut(inner))
    return out

def rx_module():
    """ELRS 2.4 GHz receiver, approx 16 x 12 x 3 plus dipole sleeve"""
    z = Z_TOP + T_TOP
    return box(16, 12, 3, -85, -20, z), cyl(2.0, 30, -85, -20, z + 1).rotate((-85, -20, z + 1), (-85, -19, z + 1), 90).translate((-12, 0, 0))

# ------------------------------------------------------------------ payload hook
HOOK_Z = 0.0
def hook_assembly():
    """printed hook mount + 9 g micro servo + latch arm. Bolts to bottom plate through HOOK_HOLES."""
    plate = box(32, 56, 4, 0, 0, -4)
    plate = try_fillet(plate, "|Z", 3)
    plate = holes(plate, HOOK_HOLES, 3.4, -5, 6)
    # servo cradle: 2 side walls with a pocket for a 23 x 12.2 x 22 servo, axis along Y
    wall1 = box(26, 4, 26, 0, -9.0, -4 - 26)
    wall2 = box(26, 4, 26, 0, 9.0, -4 - 26)
    cradle = wall1.union(wall2)
    # hook body: a J profile in the XZ plane, 10 mm thick in Y, hanging under the cradle
    prof = (W("XZ").moveTo(-10, -30).lineTo(-10, -52).threePointArc((-3, -64), (8, -60)).lineTo(11, -52)
            .lineTo(8, -50).threePointArc((2, -55), (-3, -52)).lineTo(-3, -30).close().extrude(5, both=True))
    hook = prof
    return plate, cradle, hook

def micro_servo():
    """9 g micro servo, 23 x 12.2 x 22 body, 32.5 long with tabs, axis along Y"""
    z = -4 - 26 + 2
    body = box(23, 12.2, 22, 0, 0, z)
    tabs = box(32.5, 12.2, 2.5, 0, 0, z + 15)
    spline = W("XZ").circle(2.5).extrude(-5).translate((-6.0, 6.1 + 0, z + 16.5))
    horn = box(5, 1.8, 24, -6.0, 8.0, z + 16.5 - 12)
    return body.union(tabs), spline, horn

def latch_arm():
    """arm on the servo horn that swings across the hook mouth (closed position)"""
    return box(4, 2.4, 40, -6.0, 10.6, -4 - 26 + 18.5 - 29).union(box(22, 2.4, 4, 4, 10.6, -4 - 26 + 18.5 - 29))

def payload_ref():
    """reference boba cup 98 mm top dia, 65 mm base, 150 mm tall hanging from the hook by its bag loop"""
    ztop = -110.0
    cup = (W("XY").workplane(offset=ztop - 150).circle(32.5).workplane(offset=150).circle(49).loft())
    lid = cyl(100, 4, 0, 0, ztop)
    straw = cyl(9, 38, 32, 0, ztop + 4)
    # bag handle: loop through the hook plus two tapes to the lid rim
    loop = cq.Solid.makeTorus(15, 2.0, cq.Vector(2, 0, -57), cq.Vector(0, 1, 0))
    tapes = []
    for s in (1, -1):
        a = cq.Vector(2, 0, -71)
        b = cq.Vector(0, s * 46, ztop)
        v = b - a
        tapes.append(cq.Solid.makeCylinder(1.3, v.Length, a, v))
    handle = W("XY").add(cq.Compound.makeCompound([loop] + tapes))
    return cup, lid, straw, handle

# =================================================================== revision 2 (fixes from the first interference pass)
def motor():
    H = MOTOR_H
    base = cyl(26, 5.0, 0, 0, 0).union(cyl(30, 1.2, 0, 0, 0))
    bell = cyl(MOTOR_D, H - 5.0, 0, 0, 5.0)
    bell = bell.faces(">Z").edges().fillet(1.5)
    for k in range(12):
        v = W("XY").slot2D(6.5, 3.2, 0).extrude(7).translate((MOTOR_D / 2 - 1.2, 0, 7.5)).rotate((0, 0, 0), (0, 0, 1), k * 30)
        bell = bell.cut(v)
    bell = bell.union(cyl(14, 1.0, 0, 0, H))
    # exposed shaft only (runs through the hub, washer and nut)
    shaft = cyl(4.95, 3.0 + 8.0 + 4.5 - 0.5, 0, 0, H + 1.0)
    return base, bell, shaft

def propeller(ccw=True):
    hub = cyl(16, 8.0, 0, 0, 0).faces(">Z").edges().fillet(2.0)
    hub = hub.cut(cyl(5.2, 9, 0, 0, -0.5))
    blade = prop_blade().translate((0, 0, 4.0))
    p = hub
    for k in range(3):
        p = p.union(blade.rotate((0, 0, 0), (0, 0, 1), k * 120))
    if not ccw:
        p = p.mirror("XZ")
    nut = cyl(9.5, 4.5, 0, 0, 8.0).cut(cyl(5.0, 6, 0, 0, 7.5))
    return p, nut

def prop_guard(sx, sy):
    root, tip, d, n, L = arm_geom(sx, sy)
    cx, cy = tip
    zr0, zr1 = Z_PROP + 1.2, Z_PROP + 10
    R_in = PROP_R + 8.0
    ring = cyl(2 * (R_in + 4), zr1 - zr0, cx, cy, zr0).cut(cyl(2 * R_in, zr1 - zr0 + 2, cx, cy, zr0 - 1))
    ring = try_fillet(ring, "%CIRCLE", 1.2)
    hub = cyl(50, 8, cx, cy, Z_BOT_TOP).cut(cyl(MOTOR_D + 0.9, 10, cx, cy, Z_BOT_TOP - 1))
    for s_ in (1, -1):
        hub = hub.cut(cyl(3.4, 10, cx + s_ * 22, cy, Z_BOT_TOP - 1))
    outward = math.atan2(sy, sx)
    g = hub.union(ring)
    for k, off in enumerate((0, math.radians(120), -math.radians(120))):
        a = outward + off
        r_in, r_out = 24.0, R_in + 2
        mx = cx + math.cos(a) * (r_in + r_out) / 2
        my = cy + math.sin(a) * (r_in + r_out) / 2
        spoke = W("XY").rect(r_out - r_in, 8).extrude(5).translate((0, 0, Z_BOT_TOP + 3)).rotate((0, 0, 0), (0, 0, 1), math.degrees(a)).translate((mx, my, 0))
        post = box(8, 10, zr1 - (Z_BOT_TOP + 3), 0, 0, Z_BOT_TOP + 3).rotate((0, 0, 0), (0, 0, 1), math.degrees(a)).translate((cx + math.cos(a) * R_in, cy + math.sin(a) * R_in, 0))
        g = g.union(spoke).union(post)
    return g

def pixhawk():
    x0, z = STACK_X, 29.0
    body = box(53.3, 39, 16.2, x0, 0, z).edges("|Z").fillet(2.5)
    body = body.faces(">Z").edges().fillet(1.2)
    lid = box(40, 28, 0.2, x0, 0, z + 16.2)
    c1 = box(46, 4.5, 5.5, x0, 19.5 + 2.25, z + 3.5)
    c2 = box(46, 4.5, 5.5, x0, -19.5 - 2.25, z + 3.5)
    usb = box(4, 9, 3.3, x0 + 26.65 + 2.0, 0, z + 5.0)
    return body, [c1, c2, usb], lid

def pi5():
    z = 10.0
    cx, cy = PI_C
    pcb = box(85, 56, 1.6, cx, cy, z).edges("|Z").fillet(3)
    pcb = holes(pcb, PI_HOLES, 2.7, z - 1, 4)
    comps = [box(21, 16, 14, cx - 42.5 + 8.5, cy + 19, z + 1.6),
             box(21, 16, 14, cx - 42.5 + 8.5, cy, z + 1.6),
             box(21, 16, 13.5, cx - 42.5 + 8.5, cy - 19, z + 1.6),
             box(50.8, 5.1, 8.5, cx + 3.5, cy + 28 - 3.5, z + 1.6),
             box(9, 7.5, 3.3, cx + 42.5 - 5, cy - 11.2, z + 1.6),
             box(7, 6.5, 3.2, cx + 42.5 - 4, cy + 2.5, z + 1.6),
             box(7, 6.5, 3.2, cx + 42.5 - 4, cy + 15, z + 1.6),
             box(14, 14, 1.2, cx - 6, cy + 2, z + 1.6)]
    cooler = box(32, 32, 14, cx - 6, cy + 2, z + 2.8 + 0.0).translate((0, 0, 0))
    cooler = cooler.faces(">Z").edges().fillet(1.0)
    # soc is 1.2 tall at z+1.6; cooler sits on it
    cooler = box(32, 32, 14, cx - 6, cy + 2, z + 2.8).faces(">Z").edges().fillet(1.0)
    fan = cyl(26, 0.6, cx - 6, cy + 2, z + 2.8 + 14)
    return pcb, comps, cooler, fan

def gs_camera():
    xf = BULK_X + 1.5                         # front face of the bulkhead
    z = 25.0
    pcb_x0 = xf + 1.8                         # standoff length 1.8
    pcb = box(1.6, 25, 24, pcb_x0 + 0.8, 0, z - 12)
    ccd = box(8, 14, 14, pcb_x0 + 1.6 + 4.0, 0, z - 7)
    lens = W("YZ").circle(7).extrude(15).translate((pcb_x0 + 1.6 + 8.0, 0, z))
    glass = W("YZ").circle(5).extrude(0.5).translate((pcb_x0 + 1.6 + 8.0 + 15, 0, z))
    return pcb, ccd, lens, glass

def bulkhead():
    t = 3.0
    x = BULK_X
    core = box(t, 32, Z_TOP - Z_BOT_TOP, x, 0, Z_BOT_TOP)
    lower = box(16, 30, 3, x - 5, 0, Z_BOT_TOP)
    upper = box(16, 30, 3, x - 5, 0, Z_TOP - 3)
    b = core.union(lower).union(upper)
    b = holes(b, BULK_HOLES_B, 3.2, Z_BOT_TOP - 1, 6)
    b = holes(b, BULK_HOLES_B, 3.2, Z_TOP - 5, 6)
    for yy in (-10.5, 10.5):
        b = b.union(W("YZ").circle(3.5).extrude(1.8).translate((x + t / 2, yy, 25 - 6)))
    return b

def rx_module():
    z = Z_TOP + T_TOP
    body = box(16, 12, 3, -85, -20, z)
    ant = cq.Solid.makeCylinder(1.5, 30, cq.Vector(-85, -26, z + 1.5), cq.Vector(0, -1, 0))
    return body, W("XY").add(ant)

def flow_bracket():
    b = box(24, 30, 3, FLOW_X, 0, -3)
    b = holes(b, FLOW_HOLES, 3.2, -4, 6)
    for yy in (-9.25, 9.25):
        b = b.union(box(20, 1.5, 12, FLOW_X, yy, -15))
    return b

def mtf01():
    body = box(29.3, 17, 11, FLOW_X, 0, -3 - 11).edges("|Z").fillet(1.5)
    flow_lens = W("XY").circle(3.2).extrude(3).translate((FLOW_X - 6, 0, -3 - 11 - 3))
    tof = box(7, 8, 3, FLOW_X + 7, 0, -3 - 11 - 3)
    return body, flow_lens, tof

def straps():
    out = []
    z0 = Z_TOP - 1.2
    z1 = Z_TOP + T_TOP + 23 + 1.2
    for x in (-28, 28):
        outer = W("YZ").rect(80.4, z1 - z0).extrude(20).translate((x - 10, 0, (z0 + z1) / 2))
        inner = W("YZ").rect(78.0, z1 - z0 - 2.4).extrude(22).translate((x - 11, 0, (z0 + z1) / 2))
        out.append(outer.cut(inner))
    return out

def battery():
    z0 = Z_TOP + T_TOP
    b = box(134, 72, 23, 0, 0, z0).edges("|Z").fillet(3)
    label = box(24, 40, 0.2, 2, 0, z0 + 23)
    return b, label

# ---- hook, servo, latch, payload
HOOK_DZ = -3.0   # hook hangs 3 mm lower than the first draft to leave room for a cradle floor
BOWL_Z = -60.0

def hook_assembly():
    plate = box(32, 56, 4, 0, 0, -4)
    plate = try_fillet(plate, "|Z", 3)
    plate = holes(plate, HOOK_HOLES, 3.4, -5, 6)
    wall1 = box(26, 4, 26, 0, -9.0, -4 - 26)
    wall2 = box(26, 4, 26, 0, 9.0, -4 - 26)
    wall2 = wall2.cut(W("XZ").circle(3.2).extrude(-6).translate((-6.0, 6.5, -11.5)))     # spline pass-through
    floor = box(26, 22, 3, 0, 0, -33)
    cradle = wall1.union(wall2).union(floor)
    prof = (W("XZ").moveTo(-10, -33).lineTo(-10, -55).threePointArc((-3, -67), (8, -63)).lineTo(11, -55)
            .lineTo(8, -53).threePointArc((2, -58), (-3, -55)).lineTo(-3, -33).close().extrude(5, both=True))
    return plate, cradle, prof

def micro_servo():
    z = -4 - 26 + 2
    body = box(23, 12.2, 22, 0, 0, z)
    tabs = box(32.5, 12.2, 2.5, 0, 0, z + 15)
    spline = cq.Solid.makeCylinder(2.5, 6.0, cq.Vector(-6.0, 6.1, -11.5), cq.Vector(0, 1, 0))
    horn = box(5, 1.8, 14, -6.0, 12.9, -25.5)
    return body.union(tabs), W("XY").add(spline), horn

def latch_arm():
    """strap from the horn down past the cradle, then a cross-bar over the hook mouth (closed position)"""
    vert = box(4, 2.4, 25.0, -6.0, 15.4, -50.5)
    cross = box(4, 24, 3, -6.0 + 0.0, 4.0, -50.5)
    bar = box(16, 3, 3, 3.0, -6.0, -50.5)
    return vert.union(box(4, 22.4, 3, -6.0, 5.2, -50.5)).union(box(14, 3, 3, -1.0, -6.0, -50.5)) if False else vert.union(box(4, 13, 3, -6.0, 9.9, -50.5)).union(box(12, 3, 3, -2.0, 4.0, -50.5))

def payload_ref():
    ztop = -110.0
    cup = (W("XY").workplane(offset=ztop - 150).circle(32.5).workplane(offset=150).circle(49).loft())
    lid = cyl(100, 4, 0, 0, ztop)
    straw = cyl(9, 38, 32, 0, ztop + 4)
    loop = cq.Solid.makeTorus(15, 2.0, cq.Vector(2, 0, BOWL_Z - 15), cq.Vector(1, 0, 0))
    tapes = []
    for s_ in (1, -1):
        a = cq.Vector(2, 0, BOWL_Z - 30)
        b = cq.Vector(0, s_ * 46, ztop)
        v = b - a
        tapes.append(cq.Solid.makeCylinder(1.3, v.Length, a, v))
    handle = W("XY").add(cq.Compound.makeCompound([loop] + tapes))
    return cup, lid, straw, handle
