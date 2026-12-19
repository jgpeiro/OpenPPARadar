"""Feed pin through the 6-layer board: microstrip on L6 (0.203 mm core) -> through hole -> microstrip on L1 (0.508 mm core).
Middle: L2..L5, 0.30 mm of FR-4 with a planes cavity closed by stitching vias at x = +-2.35, y = -a..b (modelled as a wall).
Half model, x = 0 is a magnetic wall. z = 0 is the top of L2 (bottom of the antenna core)."""
import sys,json,pickle,time,numpy as np
mm=1e-3
def run(v,f=(24,28,5),edge=.12,res=.3,keep=False,hm=.30,xw=2.35,yw=(2.35,2.35),load='line',loss=False):
    """v: r antipad L2, r antipad L5, pad radius L6, width and length of the matching line on L6"""
    import emerge as em
    ra2,ra5,rp,wm,lm=v; t0=time.time(); m=em.Simulation('pin',loglevel='ERROR'); g=em.geo; hA,hB=.508,.203; X=2.35; Y=3.6; r0=.15
    za,zb=0,-hm                      # L2 and L5 planes
    B=lambda x0,x1,y0,y1,z0,z1:g.Box((x1-x0)*mm,(y1-y0)*mm,(z1-z0)*mm,(x0*mm,y0*mm,z0*mm))
    sA=B(0,X,-Y,Y,za,za+hA).set_material(em.Material(er=3.55,tand=.0027)); aA=B(0,X,-Y,Y,za+hA,za+hA+3.)
    sB=B(0,X,-Y,Y,zb-hB,zb).set_material(em.Material(er=3.55,tand=.0027)); aB=B(0,X,-Y,Y,zb-hB-2.5,zb-hB)
    # cavity between the planes; planes exist as PEC sheets with half-disc holes
    mid=B(0,xw,-yw[0],yw[1],zb,za).set_material(em.Material(er=4.3,tand=.018))
    n=12; arc=lambda r:[(r*np.sin(a),-r*np.cos(a)) for a in np.linspace(0,np.pi,n+1)]
    def plate(r,z,x1,y0,y1): p=[(0,y0),(x1,y0),(x1,y1),(0,y1)]+arc(r)[::-1]; return g.XYPolygon([a*mm for a,_ in p],[b*mm for _,b in p]).geo(em.GCS.displace(0,0,z*mm))
    p2=plate(ra2,za,X,-Y,Y); p5=plate(ra5,zb,X,-Y,Y)
    q=arc(r0); cyl=lambda z0,z1:g.XYPolygon([a*mm for a,_ in q],[b*mm for _,b in q]).extrude((z1-z0)*mm,em.GCS.displace(0,0,z0*mm))
    sA=g.subtract(sA,cyl(za,za+hA)); mid=g.subtract(mid,cyl(zb,za)); sB=g.subtract(sB,cyl(zb-hB,zb))
    wA,wB=1.08,.414; LA,LB=3.0,3.0
    from shapely.geometry import box,Point; from shapely.ops import unary_union
    hp=box(0,-9,9,9)
    tA=unary_union([box(0,0,wA/2,LA),Point(0,0).buffer(.30,8)]).intersection(hp); tB=unary_union([box(0,-LB,wB/2,0),box(0,-lm,wm/2,0),Point(0,0).buffer(rp,8)]).intersection(hp)
    P=lambda s,z:(lambda c:g.XYPolygon([a*mm for a,_ in c],[b*mm for _,b in c]).geo(em.GCS.displace(0,0,z*mm)))(list(s.exterior.coords)[:-1])
    cA,cB=P(tA,za+hA),P(tB,zb-hB)
    FA=g.Plate(np.array([0,LA,za])*mm,np.array([wA/2,0,0])*mm,np.array([0,0,hA])*mm); FB=g.Plate(np.array([0,-LB,zb-hB])*mm,np.array([wB/2,0,0])*mm,np.array([0,0,hB])*mm)
    m.commit_geometry(); m.mw.set_frequency_range(f[0]*1e9,f[1]*1e9,f[2]); m.mw.set_resolution(res)
    for s in (cA,cB): m.mesher.set_boundary_size(s,edge*mm,growth_rate=2.2)
    m.generate_mesh()
    for s in (sA,aA,sB,aB,mid): m.mw.bc.PMC(s.face('-x'))
    m.mw.bc.AbsorbingBoundary(aA.face('+z'))
    for s in (sA,aA): m.mw.bc.PMC(s.face('+x'))
    for s in (cA,cB): m.mw.bc.ThinConductor(s,material=em.lib.COPPER,thickness=35e-6) if loss else m.mw.bc.PEC(s)
    for s in (p2,p5): m.mw.bc.PEC(s)
    m.mw.bc.LumpedPort(FB,1,width=wB/2*mm,height=hB*mm,direction=(0,0,1),Z0=100); m.mw.bc.LumpedPort(FA,2,width=wA/2*mm,height=hA*mm,direction=(0,0,1),Z0=100)
    d=m.mw.run_sweep(); G=d.scalar.grid; S=np.array([[np.asarray(G.S(i+1,j+1)) for j in (0,1)] for i in (0,1)]); o=dict(f=np.asarray(G.freq),S=S,t=time.time()-t0,tets=m.mesh.n_tets,v=v)
    return (o,m,d) if keep else o
db=lambda x:np.round(20*np.log10(abs(x)),2)
if __name__=='__main__':
    for v in ([.45,.45,.25,.414,.5],[.6,.6,.25,.414,.5]): o=run(v); print(v,round(o['t'],1),o['tets'],'S11',db(o['S'][0,0]),'S21',db(o['S'][1,0]),'rec',abs(o['S'][0,1]-o['S'][1,0]).max().round(3),flush=True)
