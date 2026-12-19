import sys; sys.path.insert(0,'/home/claude/cad')
import numpy as np, trimesh, vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
sc=trimesh.load('/home/claude/out/drone.glb')
def build(include_payload=False):
    ren=vtk.vtkRenderer(); ren.SetBackground(0.93,0.94,0.96); ren.SetBackground2(1,1,1); ren.GradientBackgroundOn()
    for name,g in sc.geometry.items():
        if name.startswith('payload') and not include_payload: continue
        v=np.asarray(g.vertices); f=np.asarray(g.faces)
        pts=vtk.vtkPoints(); pts.SetData(numpy_to_vtk(v,deep=True))
        cells=vtk.vtkCellArray(); arr=np.hstack([np.full((len(f),1),3),f]).astype(np.int64).ravel()
        cells.SetCells(len(f),numpy_to_vtkIdTypeArray(arr,deep=True))
        pd=vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
        nm=vtk.vtkPolyDataNormals(); nm.SetInputData(pd); nm.SetFeatureAngle(35); nm.SplittingOn(); nm.Update()
        mp=vtk.vtkPolyDataMapper(); mp.SetInputConnection(nm.GetOutputPort())
        a=vtk.vtkActor(); a.SetMapper(mp)
        c=g.visual.face_colors[0]/255.0
        a.GetProperty().SetColor(*c[:3]); a.GetProperty().SetOpacity(float(c[3]))
        a.GetProperty().SetSpecular(0.35); a.GetProperty().SetSpecularPower(30)
        ren.AddActor(a)
    return ren
def shot(ren,path,pos,fp,up=(0,0,1),size=(1800,1200),par=None):
    rw=vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.AddRenderer(ren); rw.SetSize(*size); rw.SetMultiSamples(8)
    cam=ren.GetActiveCamera(); cam.SetPosition(*pos); cam.SetFocalPoint(*fp); cam.SetViewUp(*up)
    if par: cam.ParallelProjectionOn(); cam.SetParallelScale(par)
    ren.RemoveAllLights(); 
    for p,i in [((600,-500,800),0.9),((-500,500,400),0.5),((0,0,-600),0.25)]:
        l=vtk.vtkLight(); l.SetPosition(*p); l.SetIntensity(i); l.SetLightTypeToSceneLight(); ren.AddLight(l)
    ren.ResetCameraClippingRange(); rw.Render()
    w=vtk.vtkWindowToImageFilter(); w.SetInput(rw); w.Update()
    wr=vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(w.GetOutputPort()); wr.Write()
c=(0,0,25)
shot(build(),'/home/claude/out/render_iso.png',(620,-620,420),c)
shot(build(),'/home/claude/out/render_iso_rear.png',(-620,620,380),c)
shot(build(),'/home/claude/out/render_top.png',(0,0,1500),c,up=(1,0,0),par=270)
shot(build(),'/home/claude/out/render_front.png',(1500,0,40),(0,0,40),par=200)
shot(build(True),'/home/claude/out/render_payload.png',(700,-700,-100),(0,0,-30))
print('ok')
