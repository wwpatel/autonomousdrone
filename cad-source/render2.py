import sys; sys.path.insert(0,'/home/claude/cad')
import numpy as np, trimesh, vtk, os
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
from PIL import Image, ImageDraw, ImageFont
OUT='/home/claude/out'; os.makedirs(OUT+'/renders',exist_ok=True)
sc=trimesh.load(OUT+'/drone.glb')
def explode_dz(n):
    if n.startswith(('battery','xt60','lead_')): return 150
    if n.startswith(('frame_top','gps','rx_','standoff_outer','scr_outer_top','scr_carrier_top','scr_mast')): return 95
    if n.startswith(('pi_case','scr_pi_lid')): return 70
    if n.startswith(('pixhawk_case_top','pixhawk_label')): return 62
    if n.startswith(('pixhawk_',)): return 38
    if n.startswith(('fc_carrier','standoff_carrier')): return 20
    if n.startswith(('pi5_','standoff_pi_up')): return 22
    if n.startswith(('esc_','standoff_stack_b')): return 0
    if n.startswith(('camera','bulkhead')): return 0
    if n.startswith(('hook','servo','latch','flow_bracket','mtf01')): return -55
    if n.startswith(('prop_','guard_','motor_')): return 0
    return 0
def build(pred, explode=False, ex_x=None):
    ren=vtk.vtkRenderer(); ren.SetBackground(.30,.31,.34); ren.SetBackground2(.62,.64,.68); ren.GradientBackgroundOn()
    for name,g in sc.geometry.items():
        if name.startswith('payload'): continue
        if not pred(name): continue
        v=np.array(g.vertices,dtype=float)
        if explode: v[:,2]+=explode_dz(name)
        f=np.asarray(g.faces)
        pts=vtk.vtkPoints(); pts.SetData(numpy_to_vtk(v,deep=True))
        cells=vtk.vtkCellArray(); arr=np.hstack([np.full((len(f),1),3),f]).astype(np.int64).ravel()
        cells.SetCells(len(f),numpy_to_vtkIdTypeArray(arr,deep=True))
        pd=vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
        nm=vtk.vtkPolyDataNormals(); nm.SetInputData(pd); nm.SetFeatureAngle(40); nm.SplittingOn(); nm.Update()
        mp=vtk.vtkPolyDataMapper(); mp.SetInputConnection(nm.GetOutputPort())
        a=vtk.vtkActor(); a.SetMapper(mp)
        c=g.visual.face_colors[0]/255.0
        a.GetProperty().SetColor(*c[:3]); a.GetProperty().SetOpacity(float(c[3]))
        a.GetProperty().SetSpecular(0.4); a.GetProperty().SetSpecularPower(40)
        ren.AddActor(a)
    return ren
def shot(ren,path,pos,fp,up=(0,0,1),size=(1800,1200),par=None,view=None):
    rw=vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.AddRenderer(ren); rw.SetSize(*size); rw.SetMultiSamples(8)
    cam=ren.GetActiveCamera(); cam.SetPosition(*pos); cam.SetFocalPoint(*fp); cam.SetViewUp(*up)
    if par: cam.ParallelProjectionOn(); cam.SetParallelScale(par)
    if view: cam.SetViewAngle(view)
    ren.RemoveAllLights()
    for p,i in [((600,-500,800),1.6),((-500,500,400),1.2),((0,0,-600),0.7),((500,500,300),0.9),((-600,-400,300),0.9)]:
        l=vtk.vtkLight(); l.SetPosition(*p); l.SetIntensity(i); l.SetLightTypeToSceneLight(); ren.AddLight(l)
    ren.ResetCameraClippingRange(); rw.Render()
    w=vtk.vtkWindowToImageFilter(); w.SetInput(rw); w.Update()
    wr=vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(w.GetOutputPort()); wr.Write()
def label(path,items,size=34):
    im=Image.open(path).convert('RGB'); d=ImageDraw.Draw(im)
    try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)
    except Exception: f=ImageFont.load_default()
    for (x,y,t) in items:
        w=d.textlength(t,font=f); d.rectangle((x-6,y-4,x+w+6,y+size+6),fill=(20,20,24)); d.text((x,y),t,fill=(255,255,255),font=f)
    im.save(path)
ALL=lambda n: True
ctr=(0,0,25)
# --- all four motors, five angles
for nm,pos in [('fl',(-520,520,420)),('fr',(-520,-520,420)),('rl',(520,520,420)),('rr',(520,-520,420))]:
    pass
D=900
shot(build(ALL),OUT+'/renders/view_front_left.png',(D*.62,D*.62,D*.5),ctr)
shot(build(ALL),OUT+'/renders/view_front_right.png',(D*.62,-D*.62,D*.5),ctr)
shot(build(ALL),OUT+'/renders/view_rear_left.png',(-D*.62,D*.62,D*.5),ctr)
shot(build(ALL),OUT+'/renders/view_rear_right.png',(-D*.62,-D*.62,D*.5),ctr)
shot(build(ALL),OUT+'/renders/view_underside.png',(1,1,-1400),(0,0,25),up=(1,0,0),par=270)
# labelled top view: image right = -Y, image up = +X, 2.222 px/mm at scale 270
p=OUT+'/renders/view_top_all_motors.png'
shot(build(ALL),p,(0,0,1500),ctr,up=(1,0,0),par=270)
s=1200/540.0
def px(x,y): return (900-y*s, 600-x*s)
M=120.2
items=[]
for nmn,(x,y,dirn) in {'FL':(M,M,'CW'),'FR':(M,-M,'CCW'),'RL':(-M,M,'CCW'),'RR':(-M,-M,'CW')}.items():
    X,Y=px(x,y); items.append((X-70,Y-130 if x>0 else Y+95,f"{nmn} motor  {dirn}"))
items.append((820,40,"FRONT (+X)"))
label(p,items)
# --- exploded
pe=OUT+'/renders/exploded_view.png'
shot(build(ALL,explode=True),pe,(520,-520,330),(0,0,95),size=(2000,1500),view=38)
# --- close-ups
def close(name,pred,pos,fp,par=None,size=(1500,1000),up=(0,0,1),view=30):
    shot(build(pred),f"{OUT}/renders/{name}.png",pos,fp,up=up,size=size,par=par,view=view)
isPi=lambda n: n.startswith(('pi5_','standoff_pi','pi_case'))
close('closeup_pi5_with_cover',lambda n: n.startswith(('pi5_','standoff_pi','pi_case','frame_bottom','scr_pi')),(-215,-190,130),(-62,0,18))
close('closeup_pi5_cover_off',lambda n: n.startswith(('pi5_','standoff_pi_up')) or n.startswith('standoff_pi_'),(-190,-170,100),(-62,0,14))
close('closeup_pi5_ports_rear',lambda n: n.startswith(('pi5_','pi_case')),(-250,95,85),(-100,0,18),view=25)
close('closeup_esc_top',lambda n: n.startswith(('esc_','standoff_stack')),(80,-90,125),(36,0,9),view=22)
close('closeup_esc_underside',lambda n: n.startswith(('esc_','standoff_stack')),(80,60,-70),(36,0,8),view=22)
close('closeup_pixhawk_closed',lambda n: n.startswith('pixhawk_') and 'pcb' not in n or n.startswith('fc_carrier'),(110,-110,115),(36,0,36),view=22)
close('closeup_pixhawk_open',lambda n: n.startswith('pixhawk_') and not n.startswith('pixhawk_case_top') and 'label' not in n,(100,-95,110),(36,0,33),view=22)
close('closeup_camera',lambda n: n.startswith(('camera_','bulkhead')),(210,-130,70),(104,0,24),view=24)
close('closeup_gps_mast',lambda n: n.startswith('gps_'),(-20,-60,150),(-85,20,125),view=22)
close('closeup_flow_sensor',lambda n: n.startswith(('mtf01_','flow_bracket')),(130,-90,-70),(62,0,-9),view=24)
close('closeup_receiver',lambda n: n.startswith(('rx_','frame_top')),(-30,-80,80),(-85,-20,52),view=22)
close('closeup_power_leads',lambda n: n.startswith(('xt60','lead_','battery_6s','esc_','frame_top')),(250,-190,160),(65,0,40),view=32)
print('rendered')
