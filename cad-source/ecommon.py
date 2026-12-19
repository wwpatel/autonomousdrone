import math, random
import cadquery as cq
from cadquery import Workplane as W
V = cq.Vector

class Grp:
    """bag of solids, rendered/exported as one compound"""
    def __init__(s): s.s = []
    def box(s, l, w, h, x, y, z, rot=0):
        b = cq.Solid.makeBox(l, w, h, V(-l / 2, -w / 2, 0))
        if rot: b = b.rotate(V(0, 0, 0), V(0, 0, 1), rot)
        s.s.append(b.translate(V(x, y, z))); return s
    def cyl(s, d, h, x, y, z, axis=(0, 0, 1)):
        s.s.append(cq.Solid.makeCylinder(d / 2, h, V(x, y, z), V(*axis))); return s
    def add(s, wp):
        v = wp.val() if hasattr(wp, "val") else wp
        s.s.append(v); return s
    def wp(s): return W("XY").add(cq.Compound.makeCompound(s.s))
    def __len__(s): return len(s.s)

def rbox(l, w, h, x, y, z, r=0.5):
    b = W("XY").box(l, w, h, centered=(True, True, False)).translate((x, y, z))
    try: b = b.edges("|Z").fillet(r)
    except Exception: pass
    return b

def scatter(rs, rc, n, x0, x1, y0, y1, z, keepout, seed, sizes=((1.0, 0.5, 0.35), (1.6, 0.8, 0.45), (2.0, 1.25, 0.5))):
    """random SMD passives (0402/0603/0805) on a board face; keepout = list of (xmin,xmax,ymin,ymax)"""
    rnd = random.Random(seed); placed = []; tries = 0
    while len(placed) < n and tries < n * 40:
        tries += 1
        l, w, h = rnd.choice(sizes); rot = rnd.choice((0, 90))
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1)
        ex, ey = (l, w) if rot == 0 else (w, l)
        r = (x - ex / 2 - 0.35, x + ex / 2 + 0.35, y - ey / 2 - 0.35, y + ey / 2 + 0.35)
        if any(not (r[1] < k[0] or r[0] > k[1] or r[3] < k[2] or r[2] > k[3]) for k in keepout + placed): continue
        placed.append(r)
        (rc if rnd.random() < 0.55 else rs).box(l, w, h, x, y, z, rot)
    return placed

def tube(g, pts, d):
    """wire as capsule chain: cylinders + sphere joints"""
    for i in range(len(pts) - 1):
        a, b = V(*pts[i]), V(*pts[i + 1]); v = b - a
        g.s.append(cq.Solid.makeCylinder(d / 2, v.Length, a, v))
    for p in pts[1:-1]:
        g.s.append(cq.Solid.makeSphere(d / 2, V(*p), angleDegrees1=-90, angleDegrees2=90))
    return g

def ring(d_out, d_in, h, x, y, z):
    return cq.Solid.makeCylinder(d_out / 2, h, V(x, y, z)).cut(cq.Solid.makeCylinder(d_in / 2, h, V(x, y, z)))

def norm(x):
    return x if isinstance(x, W) else W("XY").add(x)
