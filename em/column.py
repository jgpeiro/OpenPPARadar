"""One antenna column of series-fed patches, fed by a pin in the centre patch. Infinite array at broadside: magnetic walls at
x = 0 (symmetry) and x = 3 mm (half the column pitch). mm; current along y."""
import sys,json,pickle,time,numpy as np
mm=1e-3; h=.508; P=6.0
def col(p,f=(25,27,9),edge=.3,res=.22,keep=False,wall=P/2,H=4.5,yend=3.5,loss=True):
    """p: n patches, W list/half widths, Lp, Lc (centre patch), Ll, wl line width, yo pin offset"""
    import emerge as em
    t0=time.time(); m=em.Simulation('col',loglevel='ERROR'); g=em.geo; n=p['n']; m_=n//2
    Lp,Lc,Ll=p['Lp'],p['Lc'],p['Ll']; yc=[0]; 
    for i in range(m_): yc.append(yc[-1]+(Lc if i==0 else Lp)/2+Ll+Lp/2)
    yc=sorted({-y for y in yc}|set(yc)); Y=yc[-1]+Lp/2+yend; W=lambda i:p['W'][abs(i-m_)]
    sub=g.Box(wall*mm,2*Y*mm,h*mm,(0,-Y*mm,-h*mm)).set_material(em.Material(er=3.55,tand=.0027)); air=g.Box(wall*mm,2*Y*mm,H*mm,(0,-Y*mm,0))
    pts=[]                                                    # half outline, right side, from bottom to top
    for i,y in enumerate(yc):
        L=Lc if i==m_ else Lp
        if i: pts+=[(p['wl']/2,y-L/2)]
        pts+=[(W(i)/2,y-L/2),(W(i)/2,y+L/2)]
        if i<n-1: pts+=[(p['wl']/2,y+L/2)]
    q=[(0,yc[0]-Lp/2)]+pts+[(0,yc[-1]+Lp/2)]
    cu=g.XYPolygon([a*mm for a,_ in q],[b*mm for _,b in q]).geo(em.GCS); pw=.30
    F=g.Plate(np.array([0,p['yo'],-h])*mm,np.array([pw/2,0,0])*mm,np.array([0,0,h])*mm)
    m.commit_geometry(); m.mw.set_frequency_range(f[0]*1e9,f[1]*1e9,f[2]); m.mw.set_resolution(res)
    m.mesher.set_boundary_size(cu,edge*mm,growth_rate=2.0); m.generate_mesh()
    m.mw.bc.AbsorbingBoundary(air.face('+z'))
    for s in ('left','right','front','back'): pass
    m.mw.bc.PMC(sub.face('-x')); m.mw.bc.PMC(air.face('-x')); m.mw.bc.PMC(sub.face('+x')); m.mw.bc.PMC(air.face('+x'))
    for o in (sub,air): m.mw.bc.AbsorbingBoundary(o.face('+y')); m.mw.bc.AbsorbingBoundary(o.face('-y'))
    if loss: m.mw.bc.ThinConductor(cu,material=em.lib.COPPER,thickness=35e-6)
    else: m.mw.bc.PEC(cu)
    m.mw.bc.LumpedPort(F,1,width=pw/2*mm,height=h*mm,direction=(0,0,1),Z0=100)
    tm=time.time()-t0; d=m.mw.run_sweep(); G=d.scalar.grid; S=np.asarray(G.S(1,1)); fr=np.asarray(G.freq)
    o=dict(f=fr,S=S,t=time.time()-t0,tm=tm,yc=yc,Y=Y,p=p)
    return (o,m,d,air) if keep else o
if __name__=='__main__':
    p=dict(n=1,W=[3.8],Lp=2.8,Lc=2.8,Ll=3.6,wl=.25,yo=.7)
    o=col(p,(23,29,13)); Z=50*(1+o['S'])/(1-o['S']); print(o['t'],o['tm']); [print('%.2f %6.1f  %5.1f %5.1f'%(a/1e9,20*np.log10(abs(b)),c.real,c.imag)) for a,b,c in zip(o['f'],o['S'],Z)]
