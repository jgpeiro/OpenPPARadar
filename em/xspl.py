"""Core board splitter in openEMS, from the same board copper as core_rf.py"""
import os,sys,time,pickle,numpy as np; from core_rf import geom,X,db; from CSXCAD import ContinuousStructure; from openEMS import openEMS; from oe_iso import edges,grade
from shapely.geometry import box,Polygon; from shapely.ops import unary_union as uu
def run(fi,co,nz,threads=2):
    h=.203; cu,g_,pk=geom(); win=box(24.5,54.6,46.6,68); C=uu(list(cu.values())).intersection(win).difference(uu([box(44.37,60,60,64),box(0,63,26.83,68),box(30,50,34,56.93)])).simplify(3e-3); ext=pk.buffer(.01,join_style=2)
    FD=openEMS(NrTS=120000,EndCriteria=1e-4); FD.SetGaussExcite(26e9,4e9); FD.SetBoundaryCond(['PML_8']*4+['PEC','PML_8']); CS=ContinuousStructure(); FD.SetCSX(CS); M=CS.GetGrid(); M.SetDeltaUnit(1e-3)
    CS.AddMaterial('s',epsilon=3.55,kappa=2*np.pi*26e9*8.854e-12*3.55*.0027).AddBox([10,40,-h],[60,80,0],priority=1); m=CS.AddConductingSheet('cu',conductivity=4e7,thickness=35e-6); gm=CS.AddMetal('gnd'); short=CS.AddMetal('short')
    def poly(prop,q,pr,z0=None):
        a=np.array(q.exterior.coords)[:-1].T
        prop.AddPolygon(points=a,norm_dir='z',elevation=0.,priority=pr) if z0 is None else prop.AddLinPoly(points=a,norm_dir='z',elevation=z0,length=h,priority=pr)
    for q in X(C):
        assert not q.interiors or True; poly(m,q,10)
        for i in q.interiors: pass
    G=win.buffer(3).difference(ext)                                   # poured ground with its via rows: solid metal down to the ground layer
    for q in X(G):
        parts=[q]
        while any(p.interiors for p in parts):
            o=[]
            for p in parts:
                if p.interiors: cx=p.interiors[0].centroid.x; b=p.bounds; o+=X(p.intersection(box(b[0]-1,b[1]-1,cx,b[3]+1)))+X(p.intersection(box(cx,b[1]-1,b[2]+1,b[3]+1)))
                else: o.append(p)
            parts=o
        for p in parts: poly(gm,p,5,-h)
    for q in X(g_): poly(gm,q,12)
    short.AddBox([29.90,64.85,0],[30.10,65.15,0],priority=12)
    r=CS.AddLumpedElement('r',ny=1,caps=True,R=100.); r.AddBox([39.51,61.90,0],[39.81,62.10,0],priority=15)
    xe=[];ye=[]
    for q in X(C):
        for a,b in zip(q.exterior.coords[:-1],q.exterior.coords[1:]):
            if abs(a[0]-b[0])<2e-3 and abs(a[1]-b[1])>.18: xe.append((a[0],1 if q.contains(Polygon([(a[0]+.01,min(a[1],b[1])+.05),(a[0]+.03,min(a[1],b[1])+.05),(a[0]+.02,max(a[1],b[1])-.05)])) else -1))
            if abs(a[1]-b[1])<2e-3 and abs(a[0]-b[0])>.18: ye.append((a[1],1 if q.contains(Polygon([(min(a[0],b[0])+.05,a[1]+.01),(min(a[0],b[0])+.05,a[1]+.03),(max(a[0],b[0])-.05,a[1]+.02)])) else -1))
    xs=grade(edges(xe,fi)+[26.83,44.37],24.5,46.6,co); ys=grade(edges(ye,fi)+[61.9,62.1,56.93],54.6,68,co); z=grade(list(np.linspace(-h,0,nz+1))+[h/nz,2*h/nz],-h,3.2,.35); xs=np.r_[24.5-co*np.arange(8,0,-1),xs,46.6+co*np.arange(1,9)]; ys=np.r_[54.6-co*np.arange(8,0,-1),ys,68+co*np.arange(1,9)]; z=np.r_[z,3.2+.35*np.arange(1,9)]
    M.AddLine('x',xs);M.AddLine('y',ys);M.AddLine('z',z); n=len(xs)*len(ys)*len(z); print('cells %.2fM'%(n/1e6),len(xs),len(ys),len(z),np.diff(xs).min().round(3),np.diff(ys).min().round(3),flush=True); P=[]
    for i,(a,b,d,e) in enumerate((([44.37,61.793,-h],[44.37,62.207,0],'x',1),([26.83,64.793,-h],[26.83,65.207,0],'x',0),([31.793,56.93,-h],[32.207,56.93,0],'y',0))):
        # lumped 50 ohm port at the line end, as in the finite element model
        k=0 if d=='x' else 1; a=list(a);b=list(b); near=lambda L,v:float(L[int(abs(L-v).argmin())]); L=xs if k==0 else ys; v=near(L,(a[k]+b[k])/2); a[k]=v;b[k]=v; P.append(FD.AddLumpedPort(i+1,50,a,b,'z',excite=e,priority=20))
    t0=time.time(); sp='/home/claude/ppar/em/oe/t_xspl'; FD.Run(sp,cleanup=True,verbose=0,numThreads=threads); f=np.linspace(25.25e9,26.75e9,61); [p.CalcPort(sp,f) for p in P]; o=dict(f=f,S=np.array([p.uf_ref/P[0].uf_inc for p in P]),cells=n,t=time.time()-t0); pickle.dump(o,open(f'/home/claude/ppar/em/oe/xspl_{nz}.pkl','wb')); return o
if __name__=='__main__':
    for a in ((.12,.3,3),(.08,.22,4)):
        o=run(*a); print('>>',a,'t %.0f'%o['t']); [print('>> %.2f'%(f/1e9),np.round(db(o['S'][:,i]),2)) for i,f in list(enumerate(o['f']))[::10]]
