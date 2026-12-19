"""Phase shifter bit in its lid pocket (5.4 mm wide) with bias chokes. 0.203 mm RO4003C. Two diode gaps, two load stubs, two chokes."""
import sys,json,pickle,time,numpy as np
from shapely.geometry import box,Polygon; from shapely.ops import unary_union
sys.path.insert(0,'../calc'); from shifter import zd,D
from bit import embed,db,dg
from iso import iso
mm=1e-3; h=.203; GAP=.25; w5,w35=.414,.715; X0,X1=-.71,4.69; wc=.12
def geo(v,Lf=2.35):
    lh,lv,wa,la,wb,lb,lc,ls=v       # lc: choke length, ls: length of the open stub that shorts it
    c=[box(-w5/2,-Lf,w5/2,lv+Lf),box(0,-w35/2,lh,w35/2),box(0,lv-w35/2,lh,lv+w35/2),box(lh-w5/2,0,lh+w5/2,lv)]
    a=[box(lh,y-wa/2,lh+w5/2+la,y+wa/2) for y in (0,lv)]; x0=lh+w5/2+la+GAP; xe=x0+lb; xc=xe-.10; ws=.6; b=[]
    for y,s in ((0,-1),(lv,1)):
        q=lambda y0,y1:(min(y0,y1),max(y0,y1)); e=y+s*(wb/2+lc); y0,y1=q(y,e+s*.05); p0,p1=q(e,e+s*ws)
        b.append(unary_union([box(x0,y-wb/2,xe,y+wb/2),box(xc-wc/2,y0,xc+wc/2,y1),box(xc+wc/2-ls,p0,xc+wc/2,p1)]))
    return [unary_union(c+a)]+b,[dict(k='v',x=0,y=-Lf,w=w5),dict(k='v',x=0,y=lv+Lf,w=w5)]+[dict(k='h',x=x0-GAP/2,y=y,w=.25) for y in (0,lv)],(X0,-Lf-.6,X1,lv+Lf+.6)
def run(P,ports,bb,f=(25.5,26.5,3),edge=.14,res=.3,H=2.5,keep=False,loss=True,gr=2.,name='pbit',sym=None,z0=50,shorts=()):
    import emerge as em
    t0=time.time(); m=em.Simulation(name,loglevel='ERROR'); g=em.geo; x0,y0,x1,y1=bb
    sub=g.Box((x1-x0)*mm,(y1-y0)*mm,h*mm,(x0*mm,y0*mm,-h*mm)).set_material(em.Material(er=3.55,tand=.0027)); air=g.Box((x1-x0)*mm,(y1-y0)*mm,H*mm,(x0*mm,y0*mm,0)); cu=[]
    pl=lambda r:g.XYPolygon([a*mm for a,_ in list(r.coords)[:-1]],[b*mm for _,b in list(r.coords)[:-1]]).geo(em.GCS)
    for p in P:
        s=pl(p.exterior)
        for i in p.interiors: s=g.subtract(s,pl(i))
        cu.append(s)
    F=[]
    for q in ports:
        if q['k']=='v': d=q.get('d','x'); F.append(g.Plate(np.array([q['x']-(q['w']/2 if d=='x' else 0),q['y']-(q['w']/2 if d=='y' else 0),-h])*mm,np.array([q['w'],0,0] if d=='x' else [0,q['w'],0])*mm,np.array([0,0,h])*mm))
        else: F.append(g.Plate(np.array([q['x']-GAP/2,q['y']-q['w']/2,0])*mm,np.array([GAP,0,0])*mm,np.array([0,q['w'],0])*mm))
    sh=[g.Plate(np.array([x,y-w/2,-h])*mm,np.array([0,w,0])*mm,np.array([0,0,h])*mm) for x,y,w in shorts]
    m.commit_geometry(); m.mw.set_frequency_range(f[0]*1e9,f[1]*1e9,f[2]); m.mw.set_resolution(res)
    for s in cu: m.mesher.set_boundary_size(s,edge*mm,growth_rate=gr)
    m.generate_mesh()
    if sym: 
        for b in (sub,air): m.mw.bc.PMC(b.face(sym))
    for s in cu: m.mw.bc.ThinConductor(s,material=em.lib.COPPER,thickness=35e-6) if loss else m.mw.bc.PEC(s)
    for s in sh: m.mw.bc.PEC(s)
    for i,(q,s) in enumerate(zip(ports,F)):
        if q['k']=='v': m.mw.bc.LumpedPort(s,i+1,width=q['w']*mm,height=h*mm,direction=(0,0,1),Z0=q.get('Z',50))
        else: m.mw.bc.LumpedPort(s,i+1,width=q['w']*mm,height=GAP*mm,direction=(1,0,0),Z0=50)
    N=len(F); d=m.mw.run_sweep(); G=d.scalar.grid; S=np.array([[np.asarray(G.S(i+1,j+1)) for j in range(N)] for i in range(N)]).transpose(2,0,1); o=dict(f=np.asarray(G.freq),S=S,t=time.time()-t0,P=P,bb=bb,ports=ports,tets=m.mesh.n_tets)
    return (o,m,d) if keep else o
def rep(o,d=D):
    a,b=embed(o,1,d)[0],embed(o,0,d)[0]; return dict(dphi=dg(a[:,1,0]/b[:,1,0]),on=db(a[:,1,0]),off=db(b[:,1,0]),rl=np.maximum(db(a[:,0,0]),db(b[:,0,0])))
START={'45':[1.87,1.97,.40,1.15,.565,.50,1.3,1.6],'90':[1.876,1.974,.198,1.10,.627,.535,1.3,1.6],'180':[1.87,1.97,.152,.73,.508,1.23,1.3,1.6]}
if __name__=='__main__':
    from scipy.optimize import least_squares
    t=sys.argv[1]; T=float(t); fn=f'pb_{t}.json'; import os
    v0=np.array(START[t] if len(sys.argv)<3 or sys.argv[2]=="new" else json.load(open(fn))); best=[1e9]; sg=[None]; cnt=[0]
    DL=dict(D,Ron=7.,Roff=7.,Coff=.03e-12)
    def res(u):
        v=v0*u; cnt[0]+=1
        try: o=iso(run,*geo(v),name="pb"+t)
        except Exception as e: print('fail',str(e)[:80],flush=True); return np.full(17,5.)
        r=rep(o); w=rep(o,DL); a,b=embed(o,1)[0],embed(o,0)[0]; e=lambda q:(abs(q)-T+180)%360-180
        c=np.concatenate([e(r['dphi'])/4,[e(w['dphi'])[1]/12],abs(a[:,0,0])*12,abs(b[:,0,0])*12,(r['on']-r['off'])*.5,r['on']*.5,[r['off'][1]*.5]]); s=float((c**2).sum())
        if s<best[0]: best[0]=s; print(cnt[0],round(s,2),np.round(v,3),{k:np.round(x,1).tolist() for k,x in r.items()},'lim',np.round(w['dphi'][1],1),flush=True); json.dump(list(map(float,v)),open(fn,'w'))
        return c
    lo=np.array([.8,.8,.7,.45,.6,.35,.7,.75]); hi=np.array([1.2,1.25,1.6,1.6,1.4,2.,1.45,1.25])
    least_squares(res,np.ones(8),bounds=(lo,hi),diff_step=.03,x_scale=.1,max_nfev=int(sys.argv[3]) if len(sys.argv)>3 else 7,xtol=1e-3,ftol=2e-3)
