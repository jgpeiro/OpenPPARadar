"""26 GHz lines of the core board, taken from the finished copper (copper.json of the KiCad board), in open air or under a lid"""
import sys,os,json,pickle,time,numpy as np
from shapely.geometry import box,Polygon,LineString; from shapely.ops import unary_union as uu
from iso import iso; mm=1e-3; W5=.414; D='/opt/k10/p/core/'
X=lambda g:[q for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and q.area>1e-4]
def geom():
    O=json.load(open(D+'copper.json')); rf=set(json.load(open(D+'rf.json'))['nets']); bd=json.load(open(D+'bd.json'))
    cu={}
    for o in O:
        if o['l']==0 and o['net'] in rf:
            for p in o['p']:
                if len(p)>2: cu.setdefault(o['net'],[]).append(Polygon(p).buffer(0))
    gnd=uu([Polygon(p).buffer(0) for o in O if o['l']==0 and o['net']=='GND' and o['ref'] in('R203','R204') for p in o['p'] if len(p)>2])
    pk=uu([Polygon(k['poly'][0],k['poly'][1:]) for k in bd['keep'] if 0 in k['l']]); return {n:uu([q.buffer(2e-4,join_style=2) for q in v]) for n,v in cu.items()},gnd,pk
def fem(win,ports,res=(),short=(),lid=None,f=(25.25,26.75,7),edge=.17,rs=.34,fmap=None,show=False,er=3.55):
    """win: window; ports: (x,y,axis,out,Z) at the end of a line, axis 'x'/'y' is the line direction, out = +1/-1 outward; y of the board points down, so it is mirrored here"""
    import emerge as em; g=em.geo; h=.203; cu,gnd,pk=geom(); t0=time.time(); M=lambda q:__import__('shapely.affinity',fromlist=['x']).scale(q,1,-1,origin=(0,0))
    w=box(*win); C=uu([q for q in cu.values()]).intersection(w); ends=[]
    for x,y,a,o,Z in ports: ends.append(box(x if o>0 else x-9,y-3,x+9 if o>0 else x,y+3) if a=='x' else box(x-3,y if o>0 else y-9,x+3,y+9 if o>0 else y))
    C=C.difference(uu(ends)) if ends else C; ext=pk.buffer(.01,join_style=2).intersection(w)
    for (x,y,a,o,Z),e in zip(ports,ends):
        cut=box(x+.6,y-3,x+9,y+3) if (a,o)==('x',1) else box(x-9,y-3,x-.6,y+3) if a=='x' else box(x-3,y+.6,x+3,y+9) if o>0 else box(x-3,y-9,x+3,y-.6); ext=ext.difference(cut)
    ext=max(X(ext),key=lambda q:q.area).simplify(.02); ext=ext.buffer(.15,join_style=2).buffer(-.15,join_style=2).simplify(.01); C=uu([c for c in X(C.intersection(ext))]).buffer(-3e-4,join_style=2).buffer(3e-4,join_style=2).simplify(2e-3); G_=gnd.intersection(ext)
    ext,C,G_=M(ext),M(C),M(G_)
    if show: return ext,C,G_
    s=em.Simulation('core',loglevel='ERROR'); pl=lambda r:g.XYPolygon([a*mm for a,_ in list(r.coords)[:-1]],[b*mm for _,b in list(r.coords)[:-1]])
    def mk(q,Z,z0):
        o=pl(q.exterior).extrude(Z*mm,em.GCS.displace(0,0,z0*mm)); return g.subtract(o,*[pl(i).extrude(Z*mm,em.GCS.displace(0,0,z0*mm)) for i in q.interiors]) if q.interiors else o
    sub=mk(ext,h,-h).set_material(em.Material(er=er,tand=.0027)); b=ext.bounds; p=1.5 if lid is None else 0; H=3.2 if lid is None else lid
    air=g.Box((b[2]-b[0]+2*p)*mm,(b[3]-b[1]+2*p)*mm,H*mm,position=((b[0]-p)*mm,(b[1]-p)*mm,0)) if lid is None else mk(ext,H,0); m=[]
    for q in X(C)+X(G_):
        z=pl(q.exterior).geo(em.GCS); z=g.subtract(z,*[pl(i).geo(em.GCS) for i in q.interiors]) if q.interiors else z; m.append(z)
    for x,y,a,o in short: m.append(g.Plate(np.array([x-(o/2 if a=='x' else .15),-y-(.15 if a=='x' else o/2),0])*mm,np.array([o if a=='x' else .3,0,0])*mm,np.array([0,.3 if a=='x' else o,0])*mm))
    F=[]
    for x,y,a,o,Z in ports:
        F.append((g.Plate(np.array([x,-y-W5/2,-h])*mm,np.array([0,W5,0])*mm,np.array([0,0,h])*mm) if a=='x' else g.Plate(np.array([x-W5/2,-y,-h])*mm,np.array([W5,0,0])*mm,np.array([0,0,h])*mm),W5,h,(0,0,1),Z))
    for x,y,a,gap in res: F.append((g.Plate(np.array([x-(gap/2 if a=='x' else .15),-y-(.15 if a=='x' else gap/2),0])*mm,np.array([gap if a=='x' else .3,0,0])*mm,np.array([0,.3 if a=='x' else gap,0])*mm),.3,gap,(1,0,0) if a=='x' else (0,1,0),100))
    s.commit_geometry(); s.mw.set_frequency_range(f[0]*1e9,f[1]*1e9,f[2]); s.mw.set_resolution(rs)
    for q in m: s.mesher.set_boundary_size(q,edge*mm,growth_rate=2.)
    s.generate_mesh()
    if lid is None: s.mw.bc.AbsorbingBoundary(air.faces('+x','-x','+y','-y','+z'))
    for q in m: s.mw.bc.ThinConductor(q,material=em.lib.COPPER,thickness=35e-6)
    for i,(q,ww,l,d,Z) in enumerate(F): s.mw.bc.LumpedPort(q,i+1,width=ww*mm,height=l*mm,direction=d,Z0=Z)
    d=s.mw.run_sweep(); gr=d.scalar.grid; N=len(F); S=np.array([[np.asarray(gr.S(i+1,j+1)) for j in range(N)] for i in range(N)]).transpose(2,0,1); o=dict(f=np.asarray(gr.freq),S=S,t=time.time()-t0,tets=s.mesh.n_tets)
    if fmap:
        import shapely; fd=d.field.find(freq=26e9); fd.excite_port(1); c=fd.cutplane(.08e-3,z=-.1e-3); o['M']=dict(x=np.asarray(c.x)*1e3,y=np.asarray(c.y)*1e3,E=np.nan_to_num(np.asarray(c.Ez))); o['P']=X(C); o['ext']=ext; o['G']=X(G_)
    return o
db=lambda v:20*np.log10(np.abs(v)+1e-12)
SPL=dict(win=(26.2,56.4,46.,68),res=[(39.66,62.,'y',.19)],short=[(30.,65.,'x',.19)],ports=[(44.3,62.,'x',1,50),(26.8,65.,'x',-1,50),(32.,56.9,'y',-1,50)])
if __name__=='__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    cu,gnd,pk=geom(); print({n:[round(v,2) for v in q.bounds] for n,q in cu.items()}); e,C,G_=fem(show=True,**SPL); f_,a=plt.subplots(figsize=(16,10)); a.plot(*e.exterior.xy,'g')
    for q in X(C): a.fill(*q.exterior.xy,'orange'); [a.fill(*i.xy,'w') for i in q.interiors]; print([round(v,2) for v in q.bounds],len(q.exterior.coords))
    for q in X(G_): a.fill(*q.exterior.xy,'gray')
    a.set_aspect('equal'); plt.savefig('/tmp/g.png',dpi=60)
