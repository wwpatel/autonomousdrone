import sys, time, itertools, json
sys.path.insert(0, '/home/claude/cad')
import cadquery as cq
import assemble as A
from params import *

R = A.REG
body = [p for p in R if p['group'] != 'fastener']
bb = {}
for p in body:
    b = p['wp'].val().BoundingBox()
    bb[p['name']] = (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)

def overlap(a, b, tol=0.05):
    return all(a[i] < b[i + 1] - tol and b[i] < a[i + 1] - tol for i in (0, 2, 4))

# known intentional contacts: none should have volume; report any with common volume > 0.5 mm3
hits = []
t0 = time.time()
cnt = 0
for p, q in itertools.combinations(body, 2):
    if not overlap(bb[p['name']], bb[q['name']]):
        continue
    cnt += 1
    try:
        c = p['wp'].val().intersect(q['wp'].val())
        v = c.Volume()
    except Exception as e:
        v = -1
    dev=lambda n: n.split('_')[0]
    emb = dev(p['name'])==dev(q['name']) or 'solder_joints' in (p['name']+q['name'])
    if abs(v) > 0.5 and not emb:
        hits.append((p['name'], q['name'], round(v, 1)))
print("bbox-overlapping pairs tested:", cnt, "time", round(time.time() - t0, 1), "s")
print("INTERFERENCES (mm3):")
for h in sorted(hits, key=lambda x: -x[2])[:60]:
    print("  ", h)
print("count", len(hits))
json.dump(hits, open('/home/claude/out/interference.json', 'w'))
