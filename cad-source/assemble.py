import math, json, csv, time, itertools
import cadquery as cq
from cadquery import Workplane as W
from params import *
import parts as P

REG = []   # registry of placed parts

def col(r, g, b, a=1.0):
    return (r, g, b, a)

C_CARBON = col(.06, .06, .07)
C_AL = col(.78, .80, .83)
C_PRINT = col(.96, .40, .06)
C_BLACK = col(.10, .10, .11)
C_STEEL = col(.55, .56, .58)
C_GOLD = col(.86, .66, .14)

def vol_cm3(wp):
    return wp.val().Volume() / 1000.0

def add(name, wp, color, bom, group, mass=None, rho=None, src="approx", note=""):
    """register a placed part. mass in grams (known) or rho in g/cc (from volume)."""
    v = vol_cm3(wp)
    m = mass if mass is not None else v * rho
    c = wp.val().Center()
    # all-black livery: matte black, with faint tonal steps so details stay readable
    lum = 0.3*color[0] + 0.59*color[1] + 0.11*color[2]
    g = 0.035 + 0.11*min(1.0, lum)
    color = (g, g, g*1.04, color[3] if len(color) > 3 else 1.0)
    REG.append(dict(name=name, wp=wp, color=color, bom=bom, group=group, mass=m, vol=v,
                    cg=(c.x, c.y, c.z), src=src, note=note))

# ----------------------------------------------------------------- frame
add("frame_bottom_plate", P.bottom_plate(), C_CARBON, "Bottom plate, 4 mm carbon fiber (unibody arms)", "frame", rho=RHO_CARBON, src="custom", note="CNC or waterjet; 3K plain weave, 4 mm")
add("frame_top_plate", P.top_plate(), C_CARBON, "Top plate, 2.5 mm carbon fiber", "frame", rho=RHO_CARBON, src="custom")
for k, wp in P.standoffs().items():
    add(k, wp, C_AL, "M3 hex standoff, aluminum (various lengths)", "hardware", rho=RHO_AL, src="catalog")
for i, wp in enumerate(P.pi_standoffs()):
    add(f"standoff_pi_{i}", wp, col(.85, .70, .20), "M2.5 x 6 brass hex standoff", "hardware", rho=8.5, src="catalog")

# ----------------------------------------------------------------- propulsion
tips = {}
names = {(1, 1): "FR", (-1, 1): "FL", (1, -1): "RR_", (-1, -1): "RL_"}
names = {(1, 1): "FL", (1, -1): "FR", (-1, 1): "RL", (-1, -1): "RR"}   # +X forward, +Y left
ccw = {"FR": True, "RL": True, "FL": False, "RR": False}               # ArduPilot QUAD X order
for (sx, sy), nm in names.items():
    root, tip, d, n, L = P.arm_geom(sx, sy)
    base, bell, shaft = P.motor()
    t = (tip[0], tip[1], Z_BOT_TOP)
    base, bell, shaft = base.translate(t), bell.translate(t), shaft.translate(t)
    # distribute the 54 g catalog mass by volume
    vs = [vol_cm3(base), vol_cm3(bell), vol_cm3(shaft)]
    vt = sum(vs)
    add(f"motor_{nm}_stator_base", base, C_BLACK, "iFlight XING 2806.5 1300KV motor", "propulsion", mass=54 * vs[0] / vt, src="datasheet:35.06x21.3, 54 g")
    add(f"motor_{nm}_bell", bell, C_GOLD, "iFlight XING 2806.5 1300KV motor", "propulsion", mass=54 * vs[1] / vt, src="datasheet:35.06x21.3, 54 g")
    add(f"motor_{nm}_shaft", shaft, C_STEEL, "iFlight XING 2806.5 1300KV motor", "propulsion", mass=54 * vs[2] / vt, src="datasheet:35.06x21.3, 54 g")
    washer = P.cyl(10, 2.0, tip[0], tip[1], Z_BOT_TOP + MOTOR_H + 1.0).cut(P.cyl(5.2, 5, tip[0], tip[1], Z_BOT_TOP + MOTOR_H - 1))
    add(f"prop_washer_{nm}", washer, C_AL, "Prop spacer washer", "propulsion", rho=RHO_AL, src="custom")
    prop, nut = P.propeller(ccw[nm])
    prop = prop.translate((tip[0], tip[1], Z_BOT_TOP + MOTOR_H + 3.0))
    nut = nut.translate((tip[0], tip[1], Z_BOT_TOP + MOTOR_H + 3.0))
    add(f"prop_{nm}_{'CCW' if ccw[nm] else 'CW'}", prop, col(.22, .24, .27, .85), "7040 3-blade 7 inch propeller", "propulsion", mass=9.0, src="approx mass")
    add(f"prop_nut_{nm}", nut, col(.15, .15, .17), "M5 lock nut", "hardware", rho=7.0, src="catalog")
    lg, ft = P.leg(sx, sy)
    add(f"leg_{nm}", lg, C_PRINT, "Landing leg (printed, PETG)", "printed", rho=RHO_PRINT, src="custom")
    add(f"leg_foot_{nm}", ft, col(.08, .08, .08), "TPU foot pad", "printed", rho=1.2, src="custom")
    # motor lead bundle on the arm top
    sp = (root[0] + n[0] * 3 + d[0] * 6, root[1] + n[1] * 3 + d[1] * 6)
    ep = (tip[0] + n[0] * 3 - d[0] * 22, tip[1] + n[1] * 3 - d[1] * 22)
    ln = math.hypot(ep[0] - sp[0], ep[1] - sp[1])
    cab = cq.Solid.makeCylinder(2.0, ln, cq.Vector(sp[0], sp[1], Z_BOT_TOP + 2.0), cq.Vector(ep[0] - sp[0], ep[1] - sp[1], 0))
    _g = P.prop_guard(sx, sy).cut(W("XY").add(cq.Solid.makeCylinder(2.6, ln, cq.Vector(sp[0], sp[1], Z_BOT_TOP + 2.0), cq.Vector(ep[0] - sp[0], ep[1] - sp[1], 0))))
    add(f"guard_{nm}", _g, C_PRINT, "Prop guard (printed, PETG)", "printed", rho=RHO_PRINT, src="custom", note="lead slot cut; split-ring variant needed if bed < 210 mm")
    add(f"motor_leads_{nm}", W("XY").add(cab), col(.9, .75, .05), "18 AWG silicone motor lead bundle", "wiring", mass=6.0, src="approx")

# ----------------------------------------------------------------- electronics (component-level)
import eboards as EB, emisc as EM
from ecommon import norm
def addp(parts, group="electronics", rho=None):
    for (nm, wp, c, bom, m, src) in parts:
        c = tuple(c) + ((1.0,) if len(c) == 3 else ())
        if m is None:
            add(nm, norm(wp), c, bom, "printed", rho=RHO_PRINT, src=src)
        else:
            add(nm, norm(wp), c, bom, group, mass=m, src=src)
addp(EB.esc(P.STACK_POSTS))
add("fc_carrier", P.fc_carrier(), C_PRINT, "FC carrier plate (printed)", "printed", rho=RHO_PRINT, src="custom")
pxp, pxconns = EB.pixhawk()
addp(pxp)
addp(EM.power_module(4, 0, Z_BOT_TOP))
PI_XF = P.PI_C[0] + 29 + 3.5
pip, pinfo = EB.pi5(P.PI_HOLES, PI_XF)
addp(pip)
addp(EM.pi_case(P.PI_HOLES, PI_XF, pinfo["soc"]))
for nm, wp in EM.pi_standoffs_up(P.PI_HOLES):
    add(nm, wp, C_AL, "M2.5 male-female hex standoff, 16 mm (Pi cover)", "hardware", rho=RHO_AL, src="catalog")
addp(EM.camera(P.BULK_X + 1.5))
add("bulkhead_front", P.bulkhead(), C_PRINT, "Front bulkhead and camera mount (printed)", "printed", rho=RHO_PRINT, src="custom")
add("gps_mast", P.gps_mast(), C_PRINT, "GPS mast (printed)", "printed", rho=RHO_PRINT, src="custom")
addp(EM.gps(-85, 20, Z_TOP + T_TOP + 68))
add("flow_bracket", P.flow_bracket(), C_PRINT, "Flow sensor bracket (printed)", "printed", rho=RHO_PRINT, src="custom")
addp(EM.mtf01(P.FLOW_X, -3 - 11))
bat, label = P.battery()
BAT_DX = -3.4
bat = bat.translate((BAT_DX, 0, 0)); label = label.translate((BAT_DX, 0, 0))
add("battery_6s1p_21700", bat, col(.10, .24, .62), "6S1P 21700 Li-ion pack, 4500 mAh class", "electronics", mass=435.0, src="approx; 6 x 70 g cells + wrap")
add("battery_label", label, col(.95, .95, .95), "Battery label", "electronics", mass=0.0, src="approx")
for i, s in enumerate(P.straps()):
    add(f"battery_strap_{i}", s, col(.25, .25, .27), "Battery strap, 20 mm hook-and-loop", "hardware", mass=4.0, src="catalog")
BAT_FRONT = 67.0 + BAT_DX
addp(EM.power_leads(BAT_FRONT, Z_TOP + T_TOP + 11.5, STACK_X + 14, run_x=81.0), group="wiring")
addp(EM.rx(-85, -20, Z_TOP + T_TOP))

# ----------------------------------------------------------------- hook
plate, cradle, hook = P.hook_assembly()
add("hook_plate", plate, C_PRINT, "Hook mount plate (printed)", "printed", rho=RHO_PRINT, src="custom")
add("hook_servo_cradle", cradle, C_PRINT, "Servo cradle (printed)", "printed", rho=RHO_PRINT, src="custom")
hook = hook.cut(P.latch_arm().translate((0, 0, 0)))
add("hook_body", hook, C_PRINT, "J hook (printed, nylon recommended)", "printed", rho=RHO_PRINT, src="custom")
sv, spl, horn = P.micro_servo()
add("servo_9g", sv, col(.10, .30, .70), "9 g micro servo (latch)", "electronics", mass=9.0, src="approx 23 x 12.2 x 22")
add("servo_spline", spl, col(.8, .8, .8), "Servo output", "electronics", mass=0.0, src="approx")
add("servo_horn", horn, col(.9, .9, .9), "Servo horn", "electronics", mass=1.0, src="approx")
add("latch_arm", P.latch_arm(), col(.8, .8, .82), "Latch arm", "hardware", rho=RHO_AL, src="custom")

# ----------------------------------------------------------------- fasteners
def fast(name, wp, bom, mass):
    add(name, wp, C_STEEL, bom, "fastener", mass=mass, src="catalog")

def nut(x, y, z, af=5.5, h=2.4):
    return P.hexpost(h, x, y, z, af=af)

# motors: 4 x M3x8 from below
for (sx, sy), nm in names.items():
    root, tip, d, n, L = P.arm_geom(sx, sy)
    for a in (-1, 1):
        for b in (-1, 1):
            x, y = tip[0] + a * MOTOR_PATTERN / 2, tip[1] + b * MOTOR_PATTERN / 2
            fast(f"scr_motor_{nm}_{a}{b}", P.screw_up(3, 6.5, x, y, 0, 2.5, 5.5), "M3 x 6 socket cap screw (motor)", 0.5)
    # guard tabs
    for s in (1, -1):
        x, y = tip[0] + s * 17.5, tip[1]
        fast(f"scr_tab_{nm}_{s}", P.screw(3, 12, x, y, Z_BOT_TOP + 8 + 0.0, 2.5, 5.5), "M3 x 12 socket cap screw (guard tab)", 0.7)
        fast(f"nut_tab_{nm}_{s}", nut(x, y, -2.4), "M3 nylon lock nut", 0.2)
    lp = P.leg_pos(sx, sy)
    for k in (1, -1):
        x, y = lp[0] + n[0] * 8 * k, lp[1] + n[1] * 8 * k
        fast(f"scr_leg_{nm}_{k}", P.screw_up(3, 10, x, y, -3, 2.5, 5.5), "M3 x 10 socket cap screw (leg)", 0.6)
        fast(f"nut_leg_{nm}_{k}", nut(x, y, Z_BOT_TOP), "M3 nylon lock nut", 0.2)

TOPZ = Z_TOP + T_TOP
for i, (x, y) in enumerate(P.OUTER_POSTS):
    fast(f"scr_outer_top_{i}", P.screw(3, 6, x, y, TOPZ + 2.5, 2.5, 5.5), "M3 x 6 socket cap screw", 0.4)
    fast(f"scr_outer_bot_{i}", P.screw_up(3, 6, x, y, 0, 2.5, 5.5), "M3 x 6 socket cap screw", 0.4)
for i, (x, y) in enumerate(P.CARRIER_POSTS):
    fast(f"scr_carrier_top_{i}", P.screw(3, 6, x, y, TOPZ + 2.5, 2.5, 5.5), "M3 x 6 socket cap screw", 0.4)
    fast(f"scr_carrier_low_{i}", P.screw(3, 5, x, y, 29.0, 1.7, 5.4), "M3 x 5 flat-head screw (carrier)", 0.3)
for i, (x, y) in enumerate(P.STACK_POSTS):
    fast(f"scr_stack_bot_{i}", P.screw_up(3, 6, x, y, 0, 2.5, 5.5), "M3 x 6 socket cap screw", 0.4)
for i, (x, y) in enumerate(P.PI_HOLES):
    fast(f"scr_pi_lid_{i}", P.screw(2.5, 5, x, y, 28.8 + 1.6, 1.6, 4.5), "M2.5 x 5 pan head screw (Pi cover)", 0.2)
    fast(f"scr_pi_bot_{i}", P.screw_up(2.5, 5, x, y, 0, 2.0, 4.5), "M2.5 x 5 screw (Pi)", 0.2)
for i, (x, y) in enumerate(P.HOOK_HOLES):
    fast(f"scr_hook_{i}", P.screw_up(3, 12, x, y, -4, 2.5, 5.5), "M3 x 12 socket cap screw (hook)", 0.7)
    fast(f"nut_hook_{i}", nut(x, y, Z_BOT_TOP), "M3 nylon lock nut", 0.2)
for i, (x, y) in enumerate(P.FLOW_HOLES):
    fast(f"scr_flow_{i}", P.screw_up(3, 9, x, y, -3 - 2.5 + 0.0, 2.5, 5.5), "M3 x 8 socket cap screw (flow bracket)", 0.5)
    fast(f"nut_flow_{i}", nut(x, y, Z_BOT_TOP), "M3 nylon lock nut", 0.2)
for i, (x, y) in enumerate(P.BULK_HOLES_B):
    fast(f"scr_bulk_low_{i}", P.screw(3, 8, x, y, Z_BOT_TOP + 3 + 2.5, 2.5, 5.5), "M3 x 8 socket cap screw (bulkhead)", 0.5)
    fast(f"nut_bulk_low_{i}", nut(x, y, -2.4), "M3 nylon lock nut", 0.2)
    fast(f"scr_bulk_up_{i}", P.screw(3, 8, x, y, TOPZ + 2.5, 2.5, 5.5), "M3 x 8 socket cap screw (bulkhead)", 0.5)
    fast(f"nut_bulk_up_{i}", nut(x, y, Z_TOP - 3 - 2.4), "M3 nylon lock nut", 0.2)
for i, (x, y) in enumerate([(-85 + 9, 20 + 9), (-85 - 9, 20 - 9)]):
    fast(f"scr_mast_{i}", P.screw(3, 8, x, y, TOPZ + 3 + 2.5, 2.5, 5.5), "M3 x 8 socket cap screw (mast)", 0.5)

# ----------------------------------------------------------------- payload (reference only)
cup, lid, straw, handle = P.payload_ref()
PAY = [("payload_cup", cup, col(.96, .93, .85, .55)), ("payload_lid", lid, col(.9, .9, .9, .7)), ("payload_straw", straw, col(.2, .6, .3, .9)), ("payload_bag_handle", handle, col(.95, .95, .95, .9))]

if __name__ == "__main__":
    print(len(REG), "parts")
