"""Antenna column fed by the real pin from layer 6: half model with magnetic walls at x = 0 and 3 mm"""
from column import *
def colpin(p,v,f=(25,27,5),edge=.25,res=.34,hm=.30,keep=False,H=4.5,tm=.018,tr=.0027):
    """v: antipad radius L2, L5, pad radius L6, matching section width and length on L6 (starting at the pin), pin y"""
    import emerge as em
    ra2,ra5,rp,wm,lm,yo=v; t0=time.time(); m=em.Simulation('colpin',loglevel='ERROR'); g=em.geo; hB=.203; X=3.; n=p['n']; m_=n//2; r0=.15
    Lp,Lc,Ll=p['Lp'],p['Lc'],p['Ll']; yc=[0]
    for i in range(m_): yc.append(yc[-1]+(Lc if i==0 else Lp)/2+Ll+Lp/2)
    yc=sorted({-y for y in yc}|set(yc)); Y=yc[-1]+Lp/2+3.5; W=lambda i:p['W'][abs(i-m_)]
    B=lambda x0,x1,y0,y1,z0,z1:g.Box((x1-x0)*mm,(y1-y0)*mm,(z1-z0)*mm,(x0*mm,y0*mm,z0*mm)); RO=em.Material(er=3.55,tand=tr)
    sA=B(0,X,-Y,Y,0,h).set_material(RO); aA=B(0,X,-Y,Y,h,h+H); LB=3.0; yb0,yb1=yo-LB-.6,yo+2.4
    sB=B(0,2.7,yb0,yb1,-hm-hB,-hm).set_material(RO); aB=B(0,2.7,yb0,yb1,-hm-hB-2.5,-hm-hB); mid=B(0,3.,yo-3.2,yo+2.4,-hm,0).set_material(em.Material(er=4.3,tand=tm))
    k=12; arc=lambda r:[(r*np.sin(a),yo-r*np.cos(a)) for a in np.linspace(0,np.pi,k+1)]; D=lambda z:em.GCS.displace(0,0,z*mm); poly=lambda q,z:g.XYPolygon([a*mm for a,_ in q],[b*mm for _,b in q]).geo(D(z))
    plate=lambda r,z,x1,y0,y1:poly([(0,y0),(x1,y0),(x1,y1),(0,y1)]+arc(r)[::-1],z)
    p2=plate(ra2,0,X,-Y,Y); p5=plate(ra5,-hm,2.7,yb0,yb1)
    cyl=lambda z0,z1:g.XYPolygon([a*mm for a,_ in arc(r0)],[b*mm for _,b in arc(r0)]).extrude((z1-z0)*mm,D(z0))
    sA=g.subtract(sA,cyl(0,h)); mid=g.subtract(mid,cyl(-hm,0)); sB=g.subtract(sB,cyl(-hm-hB,-hm))
    pts=[]
    for i,y in enumerate(yc):
        L=Lc if i==m_ else Lp
        if i: pts+=[(p['wl']/2,y-L/2)]
        pts+=[(W(i)/2,y-L/2),(W(i)/2,y+L/2)]
        if i<n-1: pts+=[(p['wl']/2,y+L/2)]
    cA=poly([(0,yc[0]-Lp/2)]+pts+[(0,yc[-1]+Lp/2)],h)
    from shapely.geometry import box,Point; from shapely.ops import unary_union
    w5=.414; tB=unary_union([box(0,yo-LB,w5/2,yo),box(0,yo-lm,wm/2,yo),Point(0,yo).buffer(rp,8)]).intersection(box(0,-90,9,90)); cB=poly(list(tB.exterior.coords)[:-1],-hm-hB)
    FB=g.Plate(np.array([0,yo-LB,-hm-hB])*mm,np.array([w5/2,0,0])*mm,np.array([0,0,hB])*mm)
    m.commit_geometry(); m.mw.set_frequency_range(f[0]*1e9,f[1]*1e9,f[2]); m.mw.set_resolution(res); m.mesher.set_boundary_size(cA,edge*mm,growth_rate=2.2); m.mesher.set_boundary_size(cB,.14*mm,growth_rate=2.2); m.generate_mesh()
    for s in (sA,aA,sB,aB,mid): m.mw.bc.PMC(s.face('-x'))
    for s in (sA,aA): m.mw.bc.PMC(s.face('+x')); m.mw.bc.AbsorbingBoundary(s.face('+y')); m.mw.bc.AbsorbingBoundary(s.face('-y'))
    m.mw.bc.AbsorbingBoundary(aA.face('+z'))
    for s in (p2,p5,cA,cB): m.mw.bc.PEC(s)
    m.mw.bc.LumpedPort(FB,1,width=w5/2*mm,height=hB*mm,direction=(0,0,1),Z0=100)
    d=m.mw.run_sweep(); G=d.scalar.grid; o=dict(f=np.asarray(G.freq),S=np.asarray(G.S(1,1)),t=time.time()-t0,tets=m.mesh.n_tets,v=v,yc=yc,Y=Y,p=p)
    return (o,m,d,aA) if keep else o
CV=json.load(open('col7_best.json')); P7=dict(n=7,W=[3.4]*4,Lp=CV[0],Lc=CV[1],Ll=CV[2],wl=CV[4],yo=CV[3]); db=lambda x:np.round(20*np.log10(abs(x)),1)
if __name__=='__main__':
    for v in ([.5,.5,.25,.414,.5,1.08],[.7,.7,.25,.414,.5,1.08],[.7,.5,.25,.3,.8,1.08]): o=colpin(P7,v); print(v,round(o['t'],1),o['tets'],db(o['S']),np.round(50*(1+o['S'])/(1-o['S']),0)[1:4],flush=True)
