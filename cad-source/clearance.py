import sys; sys.path.insert(0,'/home/claude/cad')
import cadquery as cq
import assemble as A
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
R={p['name']:p for p in A.REG}
def dist(a,b):
    d=BRepExtrema_DistShapeShape(R[a]['wp'].val().wrapped,R[b]['wp'].val().wrapped); d.Perform(); return d.Value()
bodies=[n for n,p in R.items() if p['group'] not in('fastener',) and not n.startswith(('prop_','motor_','guard_','leg','standoff','frame','servo','hook','latch','battery_strap','mtf','flow'))]
print("Prop blade clearance (mm) to nearest non-propulsion part:")
for pn in [n for n in R if n.startswith('prop_') and not n.startswith('prop_nut') and not n.startswith('prop_washer')]:
    m=min((dist(pn,o),o) for o in ['pi5_part_0','pi5_part_2','pixhawk_6c_mini_body','battery_6s1p_21700','frame_top_plate','bulkhead_front','esc_4in1_pcb','camera_pcb','gps_unit' if 'gps_unit' in R else 'frame_top_plate'] if o in R)
    g=min(dist(pn,o) for o in R if o.startswith('guard_'))
    print(f"  {pn}: nearest body {m[1]} {m[0]:.1f}; nearest guard {g:.1f}")
