import sys, os, csv, json, collections
sys.path.insert(0,'/home/claude/cad')
import cadquery as cq, numpy as np, trimesh
import assemble as A
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
OUT='/home/claude/out'; os.makedirs(OUT+'/stl',exist_ok=True)
REG=A.REG
WIRING=40.0
# --- STEP assembly (colored, named)
asm=cq.Assembly(name="boba_drone_quad7")
for p in REG:
    asm.add(p['wp'].val(), name=p['name'], color=cq.Color(*p['color']))
asm.save(OUT+'/drone_assembly.step')
# --- per-device STEP files (electronics detail)
os.makedirs(OUT+'/electronics',exist_ok=True)
DEV={'esc_4in1':('esc_',),'pixhawk_6c_mini':('pixhawk_',),'raspberry_pi5_with_cover':('pi5_','pi_case_','standoff_pi_up'),
     'camera_global_shutter':('camera_',),'gps_m10':('gps_base','gps_cap','gps_groove','gps_patch','gps_arrow','gps_safety','gps_leds','gps_connector','gps_cable'),
     'mtf01_flow_tof':('mtf01_',),'elrs_receiver':('rx_',),'power_module_bec':('pm_',),'battery_xt60_leads':('xt60_','lead_')}
for dn,pref in DEV.items():
    a=cq.Assembly(name=dn)
    for p in REG:
        if p['name'].startswith(pref): a.add(p['wp'].val(),name=p['name'],color=cq.Color(*p['color']))
    a.save(f'{OUT}/electronics/{dn}.step')
a=cq.Assembly(name='all_electronics')
for p in REG:
    if any(p['name'].startswith(x) for pr in DEV.values() for x in pr): a.add(p['wp'].val(),name=p['name'],color=cq.Color(*p['color']))
a.save(OUT+'/electronics/all_electronics.step')
# --- payload reference STEP separate
pa=cq.Assembly(name="payload_reference")
for n,wp,c in A.PAY: pa.add(wp.val(),name=n,color=cq.Color(*c))
pa.save(OUT+'/payload_reference.step')
# --- STL printed parts + GLB scene
scene=trimesh.Scene()
for p in REG:
    sh=p['wp'].val()
    verts,tris=sh.tessellate(0.15,0.3)
    if not tris: continue
    m=trimesh.Trimesh(np.array([[v.x,v.y,v.z] for v in verts]),np.array(tris),process=False)
    m.visual.face_colors=[int(c*255) for c in p['color'][:3]]+[int(p['color'][3]*255)]
    scene.add_geometry(m,node_name=p['name'],geom_name=p['name'])
    if p['group']=='printed': m.export(f"{OUT}/stl/{p['name']}.stl")
for n,wp,c in A.PAY:
    verts,tris=wp.val().tessellate(0.3,0.3)
    m=trimesh.Trimesh(np.array([[v.x,v.y,v.z] for v in verts]),np.array(tris),process=False)
    m.visual.face_colors=[int(x*255) for x in c[:3]]+[int(c[3]*255)]
    scene.add_geometry(m,node_name=n,geom_name=n)
scene.export(OUT+'/drone.glb')
# --- BOM
groups=collections.OrderedDict()
for p in REG:
    key=(p['bom'],p['group'],p['src'])
    g=groups.setdefault(key,dict(qty=0,mass=0.0,names=[]))
    g['qty']+=1; g['mass']+=p['mass']; g['names'].append(p['name'])
with open(OUT+'/BOM.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['item','group','qty','mass_g_total','dimension_source','part_names'])
    for (bom,grp,src),g in groups.items():
        w.writerow([bom,grp,g['qty'],round(g['mass'],1),src,';'.join(g['names'][:4])+(' ...' if len(g['names'])>4 else '')])
# --- mass / CG
M=sum(p['mass'] for p in REG)+WIRING
cgx=(sum(p['mass']*p['cg'][0] for p in REG)+WIRING*20)/M
cgy=(sum(p['mass']*p['cg'][1] for p in REG)+WIRING*0)/M
cgz=(sum(p['mass']*p['cg'][2] for p in REG)+WIRING*14)/M
gm=collections.Counter()
for p in REG: gm[p['group']]+=p['mass']
print("parts",len(REG),"total g",round(M,1),"CG",round(cgx,2),round(cgy,2),round(cgz,2))
print({k:round(v,1) for k,v in gm.items()}, "wiring",WIRING)
json.dump(dict(parts=len(REG),mass_g=M,cg_mm=[cgx,cgy,cgz],groups=gm),open(OUT+'/mass.json','w'),default=float)
# hover check
thrust_per_motor_hover=(M+0)/4
print("hover per motor g",round(thrust_per_motor_hover,0))
