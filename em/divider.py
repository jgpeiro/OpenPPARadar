"""1:16 divider in 3D: right half (8 outputs) with a magnetic wall at x = 0, in lid channels that follow the lines. 0.203 mm core."""
import sys,os,json,pickle,time,numpy as np
sys.path.insert(0,'../calc')
from shapely.geometry import box,Polygon,LineString,MultiPolygon; from shapely.ops import unary_union
from pbit import run,db,dg
from scipy.optimize import brentq
from lines import line
L=line(.203,3.55,.0027); ZZ=sorted(L); WW=[L[z]['w'] for z in ZZ]; LG=[L[z]['lg'] for z in ZZ]; wz=lambda Z:float(np.interp(Z,ZZ,WW)) if Z>=36 else .70; q4=lambda Z:float(np.interp(Z,ZZ,LG))/4
T=json.load(open('../calc/taper.json')); w5=wz(50)
def seg(a,b,w): (x0,y0),(x1,y1)=a,b; return box(min(x0,x1)-(w/2 if x0==x1 else 0),min(y0,y1)-(w/2 if y0==y1 else 0),max(x0,x1)+(w/2 if x0==x1 else 0),max(y0,y1)+(w/2 if y0==y1 else 0))
def corner(x,y,w,sx,sy):      # mitred bend filling the corner; arms go to (x+sx..) and (y+sy..)
    h=w/2; c=.62*w; p=[(x-sx*h,y-sy*h),(x+sx*h,y-sy*h),(x+sx*h,y+sy*h),(x-sx*h,y+sy*h)]; return Polygon([(x-sx*h+sx*c*1.0,y-sy*h),(x+sx*h,y-sy*h),(x+sx*h,y+sy*h),(x-sx*h,y+sy*h),(x-sx*h,y-sy*h+sy*c*1.0)])
TJ=json.load(open('div_tee.json')) if os.path.exists('div_tee.json') else {}
def tee(x,y,xl,xr,pl,pr,yt,yi,name='',v=None):
    """power comes up from (x,yi) to the junction at (x,y); arms to xl and xr with power shares pl, pr; then up to yt. v = factors: input transformer length and width, left arm length and width, right arm length and width"""
    v=v or TJ.get(name) or [1.]*6; Zj=25.; Zin=np.sqrt(50*Zj); wi=wz(Zin)*v[1]; o=[seg((x,yi),(x,y),w5),seg((x,y-q4(Zin)*v[0]),(x,y),wi)]
    for xe,p,kl,kw in ((xl,pl,v[2],v[3]),(xr,pr,v[4],v[5])):
        s=1 if xe>x else -1; Z=Zj/p; Zt=np.sqrt(Z*50); l=q4(Zt)*kl; o+=[seg((x,y),(x+s*l,y),wz(Zt)*kw),seg((x+s*l*.98,y),(xe-s*w5/2,y),w5),corner(xe,y,w5,-s,1),seg((xe,y+w5/2),(xe,yt),w5)]
    return o
WK=json.load(open('div_wk.json')) if os.path.exists('div_wk.json') else [.60,.55,.24,.57,1.]
def wilk(x,y,yt,yi,v=None,g=.30):
    """equal Wilkinson: arms go out, up, back in, up to the resistor, so that no line is left between arm and resistor; outputs jog to x -+ 3. v = r, height, arm width, upper height, input width factor"""
    r,hh,w,hu,ki=v or WK; rt=g/2+w/2; yo=y+hh+hu; wi=w5*ki; o=[seg((x,yi),(x,y),wi)]
    for s in (-1,1):
        xs=x+s*r; xr=x+s*rt; o+=[seg((x,y),(xs,y),w),seg((xs,y),(xs,y+hh),w),seg((xr,y+hh),(xs,y+hh),w),seg((xr,y+hh),(xr,yo),w),box(min(x,xs)-w/2 if 0 else min(xs-s*0,xs),y-w/2,max(xs,xs),y+w/2) if 0 else seg((xs,y-w/2),(xs,y),w),seg((xs,y+hh),(xs,y+hh+w/2),w),seg((xr,y+hh-w/2),(xr,y+hh),w),seg((x+s*g/2,yo),(x+s*3-s*w5/2,yo),w5),corner(x+s*3,yo,w5,-s,1),seg((x+s*3,yo+w5/2),(x+s*3,yt),w5)]
    return o,(x,yo)
def tree(qi=1.40,wi=1.27,qw=None):
    y1,y2,y3,y4,yt=4.0,8.0,12.0,15.3,18.6; a=[]; R=[]
    a+=[seg((0,0),(0,y1),w5),seg((0,y1-q4(35.4)*qi),(0,y1),wz(35.4)*wi),seg((0,y1),(24-w5/2,y1),w5),corner(24,y1,w5,-1,1)]
    a+=tee(24,y2,12,36,T['top'][0],T['top'][1],y3-.01,y1+w5/2,'top'); a+=tee(12,y3,6,18,*T['inner'],y4,y2+w5/2,'inner'); a+=tee(36,y3,30,42,*T['outer'],y4,y2+w5/2,'outer')
    for x in (6,18,30,42): o,r=wilk(x,y4,yt,y3+w5/2,v=qw); a+=o; R.append(r)
    return a,R,yt
def build(**k):
    a,R,yt=tree(**k); c=unary_union([p.buffer(1e-4,join_style=2) for p in a]).buffer(-1e-4,join_style=2).simplify(1e-3); hp=box(0,-9,99,99); c=c.intersection(hp); c=[c] if c.geom_type=='Polygon' else list(c.geoms); return c,R,yt
def fem(P,R,vp,sym,f=(25.5,26.5,3),edge=.2,res=.36,m=1.55,extra=()):
    """P copper polygons, R resistor spots (x,y), vp vertical ports (x,y,width,Z,outward dir +1/-1), sym: magnetic wall at x=0"""
    import emerge as em; mm=1e-3; h=.203; H=2.5; t0=time.time(); U=unary_union(P); e0=0 if sym else -99
    ext=unary_union([U.buffer(m,join_style=2)]+[box(x-w5/2-m,min(y-1*o,y+.6*o),x+w5/2+m,max(y-1*o,y+.6*o)) for x,y,w,Z,o in vp]); ymin=min(-.6 if sym=='odd' else 99,min(y+.6*o for x,y,w,Z,o in vp)); ymax=max(y+.6*o for x,y,w,Z,o in vp); ext=ext.intersection(box(e0,ymin,99,ymax)).simplify(.01)
    ext=unary_union([ext.buffer(.8,join_style=2).buffer(-.8,join_style=2)]).simplify(.01); s=em.Simulation('div',loglevel='ERROR'); g=em.geo
    pl=lambda r,z=0:g.XYPolygon([a*mm for a,_ in list(r.coords)[:-1]],[b*mm for _,b in list(r.coords)[:-1]])
    mk=lambda Z,z0:(lambda o:g.subtract(o,*[pl(i).extrude(Z*mm,em.GCS.displace(0,0,z0*mm)) for i in ext.interiors]) if ext.interiors else o)(pl(ext.exterior).extrude(Z*mm,em.GCS.displace(0,0,z0*mm)))
    sub=mk(h,-h).set_material(em.Material(er=3.55,tand=.0027)); air=mk(H,0); cu=[]
    for p in P:
        q=pl(p.exterior).geo(em.GCS)
        for i in p.interiors: q=g.subtract(q,pl(i).geo(em.GCS))
        cu.append(q)
    F=[]
    for x,y,w,Z,o in vp:
        x0=0 if (sym and x==0) else x-w/2; ww=w/2 if (sym and x==0) else w; F.append((g.Plate(np.array([x0,y,-h])*mm,np.array([ww,0,0])*mm,np.array([0,0,h])*mm),ww,h,(0,0,1),Z))
    for x,y in R: F.append((g.Plate(np.array([x-.15,y-.15,0])*mm,np.array([.3,0,0])*mm,np.array([0,.3,0])*mm),.3,.3,(1,0,0),100))
    s.commit_geometry(); s.mw.set_frequency_range(f[0]*1e9,f[1]*1e9,f[2]); s.mw.set_resolution(res)
    for q in cu: s.mesher.set_boundary_size(q,edge*mm,growth_rate=2.3)
    s.generate_mesh()
    if sym:
        for b in (sub,air): (s.mw.bc.PEC if sym=='odd' else s.mw.bc.PMC)(b.face('-x'))
    for q in cu: s.mw.bc.ThinConductor(q,material=em.lib.COPPER,thickness=35e-6)
    for i,(p,w,l,d,Z) in enumerate(F): s.mw.bc.LumpedPort(p,i+1,width=w*mm,height=l*mm,direction=d,Z0=Z)
    d=s.mw.run_sweep(); G=d.scalar.grid; N=len(F); S=np.array([[np.asarray(G.S(i+1,j+1)) for j in range(N)] for i in range(N)]).transpose(2,0,1); return dict(f=np.asarray(G.freq),S=S,t=time.time()-t0,tets=s.mesh.n_tets,P=P,ext=ext,R=R),s,d
def fuse(a): c=unary_union([p.buffer(1e-4,join_style=2) for p in a]).buffer(-1e-4,join_style=2).simplify(1e-3); return [c] if c.geom_type=='Polygon' else list(c.geoms)
def solve(f=(25.5,26.5,3),edge=.2,res=.36,m=1.55,odd=False,**k):
    P,R,yt=build(**k); o,s,d=fem(P,R,([] if odd else [(0,0,w5,100,-1)])+[(x,yt,w5,50,1) for x in range(3,48,6)],'odd' if odd else True,f,edge,res,m); o['yt']=yt; return o,s,d
def show(o):
    p=np.array(T['p']); want=np.repeat(p/p.sum()/2,2)
    for i,f in enumerate(o['f']):
        s=o['S'][i]; b=s[1:9,0]; e=10*np.log10(abs(b)**2/(abs(b)**2).sum()/want); ph=dg(b/b[0]); print('%.2f in %.1f loss %.2f amp err'%(f/1e9,db(s[0,0]),-10*np.log10((abs(b)**2).sum())),np.round(e,1),'ph',np.round(ph),'out',np.round(db(np.diag(s)[1:9])).astype(int),'iso',np.round(db(s[2,1]),1),flush=True)
if __name__=='__main__':
    P,R,yt=build(); import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; plt.figure(figsize=(14,6))
    for p in P: plt.fill(*p.exterior.xy,'orange',alpha=.6); [plt.fill(*i.xy,'w') for i in p.interiors]
    plt.axis('equal'); plt.savefig('/tmp/div.png',dpi=70); print(len(P),T)
