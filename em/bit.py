"""90 degree bit on 0.203 mm RO4003C in 3D: branch-line hybrid, two diode gaps, two open stubs. Diodes are added as circuits."""
import sys,json,pickle,time,numpy as np
from shapely.geometry import box,Polygon; from shapely.ops import unary_union
sys.path.insert(0,'../calc'); from shifter import zd,D
mm=1e-3; h=.203; GAP=.25; w5,w35=.414,.715
def geo(v):
    """v: lh, lv, wa, la, wb, lb : centre-line lengths of the hybrid, load line, stub"""
    lh,lv,wa,la,wb,lb=v; Lf=2.0
    c=[box(-w5/2,-Lf,w5/2,lv+Lf),box(0,-w35/2,lh,w35/2),box(0,lv-w35/2,lh,lv+w35/2),box(lh-w5/2,0,lh+w5/2,lv)]
    a=[box(lh,y-wa/2,lh+w5/2+la,y+wa/2) for y in (0,lv)]; x0=lh+w5/2+la+GAP; b=[box(x0,y-wb/2,x0+lb,y+wb/2) for y in (0,lv)]
    return [unary_union(c+a)]+b,[dict(k='v',x=0,y=-Lf,w=w5,u=0),dict(k='v',x=0,y=lv+Lf,w=w5,u=0)]+[dict(k='h',x=x0-GAP/2,y=y,w=.25) for y in (0,lv)],(-1.2,-Lf-.6,x0+lb+1.0,lv+Lf+.6)
def run(v,f=(25,27,5),edge=.1,res=.3,H=2.5,keep=False,loss=True):
    import emerge as em
    t0=time.time(); P,ports,bb=geo(v); m=em.Simulation('bit',loglevel='ERROR'); g=em.geo; x0,y0,x1,y1=bb
    sub=g.Box((x1-x0)*mm,(y1-y0)*mm,h*mm,(x0*mm,y0*mm,-h*mm)).set_material(em.Material(er=3.55,tand=.0027)); air=g.Box((x1-x0)*mm,(y1-y0)*mm,H*mm,(x0*mm,y0*mm,0))
    cu=[g.XYPolygon([a*mm for a,_ in list(p.exterior.coords)[:-1]],[b*mm for _,b in list(p.exterior.coords)[:-1]]) for p in P]; cu=[]
    for p in P:
        s=g.XYPolygon([a*mm for a,_ in list(p.exterior.coords)[:-1]],[b*mm for _,b in list(p.exterior.coords)[:-1]]).geo(em.GCS)
        for i in p.interiors: s=g.subtract(s,g.XYPolygon([a*mm for a,_ in list(i.coords)[:-1]],[b*mm for _,b in list(i.coords)[:-1]]).geo(em.GCS))
        cu.append(s)
    F=[g.Plate(np.array([q['x']-q['w']/2,q['y'],-h])*mm,np.array([q['w'],0,0])*mm,np.array([0,0,h])*mm) if q['k']=='v' else g.Plate(np.array([q['x']-GAP/2,q['y']-q['w']/2,0])*mm,np.array([GAP,0,0])*mm,np.array([0,q['w'],0])*mm) for q in ports]
    m.commit_geometry(); m.mw.set_frequency_range(f[0]*1e9,f[1]*1e9,f[2]); m.mw.set_resolution(res)
    for s in cu: m.mesher.set_boundary_size(s,edge*mm,growth_rate=2.)
    m.generate_mesh()
    for s in cu: m.mw.bc.ThinConductor(s,material=em.lib.COPPER,thickness=35e-6) if loss else m.mw.bc.PEC(s)
    for i,(q,s) in enumerate(zip(ports,F)):
        if q['k']=='v': m.mw.bc.LumpedPort(s,i+1,width=q['w']*mm,height=h*mm,direction=(0,0,1),Z0=50)
        else: m.mw.bc.LumpedPort(s,i+1,width=q['w']*mm,height=GAP*mm,direction=(1,0,0),Z0=50)
    d=m.mw.run_sweep(); G=d.scalar.grid; S=np.array([[np.asarray(G.S(i+1,j+1)) for j in range(4)] for i in range(4)]).transpose(2,0,1); o=dict(f=np.asarray(G.freq),S=S,t=time.time()-t0,P=P,bb=bb)
    return (o,m,d) if keep else o
def embed(o,on,d=D):
    f=o['f']; S=o['S']; z=zd(f,on,d); G=(z-50)/(z+50); g=G[:,None,None]*np.eye(2); a,b,c,q=S[:,:2,:2],S[:,:2,2:],S[:,2:,:2],S[:,2:,2:]; X=np.linalg.solve(np.eye(2)-q@g,c); return a+b@g@X,g@X
db=lambda x:20*np.log10(abs(x)); dg=lambda x:np.degrees(np.angle(x))
def rep(o,d=D):
    a,b=embed(o,1,d)[0],embed(o,0,d)[0]; return dict(dphi=dg(a[:,1,0]/b[:,1,0]),on=db(a[:,1,0]),off=db(b[:,1,0]),rl=np.maximum(db(a[:,0,0]),db(b[:,0,0])))
if __name__=='__main__':
    X=json.load(open('../calc/shifter.json'))['90']; v=[1.718,1.762,X['w'][0],X['x'][1],X['w'][1],X['x'][3]]
    for e in (.14,.1,.07): o=run(v,edge=e); r=rep(o); print(e,round(o['t'],1),{k:np.round(x,1).tolist() for k,x in r.items()},flush=True)
