"""Centre column of five (four neighbours in the half model): coupling, pattern of the driven column, scan match"""
from column import *
import sys
def emb(p,nc=2,f=(25.57,25.57,1),edge=.3,res=.36,margin=4.0,H=4.5,loss=True):
    import emerge as em
    t0=time.time(); m=em.Simulation('emb',loglevel='ERROR'); g=em.geo; n=p['n']; m_=n//2; Lp,Lc,Ll=p['Lp'],p['Lc'],p['Ll']; yc=[0]
    for i in range(m_): yc.append(yc[-1]+(Lc if i==0 else Lp)/2+Ll+Lp/2)
    yc=sorted({-y for y in yc}|set(yc)); Y=yc[-1]+Lp/2+3.5; X=nc*P+3+margin; W=lambda i:p['W'][abs(i-m_)]
    sub=g.Box(X*mm,2*Y*mm,h*mm,(0,-Y*mm,-h*mm)).set_material(em.Material(er=3.55,tand=.0027)); air=g.Box(X*mm,2*Y*mm,H*mm,(0,-Y*mm,0)); half=[]
    for i,y in enumerate(yc):
        L=Lc if i==m_ else Lp
        if i: half+=[(p['wl']/2,y-L/2)]
        half+=[(W(i)/2,y-L/2),(W(i)/2,y+L/2)]
        if i<n-1: half+=[(p['wl']/2,y+L/2)]
    cu=[];F=[];pw=.3
    q=[(0,yc[0]-Lp/2)]+half+[(0,yc[-1]+Lp/2)]; cu.append(g.XYPolygon([a*mm for a,_ in q],[b*mm for _,b in q]).geo(em.GCS))
    F.append(g.Plate(np.array([0,p['yo'],-h])*mm,np.array([pw/2,0,0])*mm,np.array([0,0,h])*mm))
    for c in range(1,nc+1):
        q=[(c*P+a,b) for a,b in half]+[(c*P-a,b) for a,b in half[::-1]]; cu.append(g.XYPolygon([a*mm for a,_ in q],[b*mm for _,b in q]).geo(em.GCS))
        F.append(g.Plate(np.array([c*P-pw/2,p['yo'],-h])*mm,np.array([pw,0,0])*mm,np.array([0,0,h])*mm))
    m.commit_geometry(); m.mw.set_frequency_range(f[0]*1e9,f[1]*1e9,f[2]); m.mw.set_resolution(res)
    for s in cu: m.mesher.set_boundary_size(s,edge*mm,growth_rate=2.4)
    m.generate_mesh(); print('tets',m.mesh.n_tets,flush=True)
    m.mw.bc.PMC(sub.face('-x')); m.mw.bc.PMC(air.face('-x')); m.mw.bc.AbsorbingBoundary(air.face('+z'))
    for o in (sub,air):
        for s in ('+x','+y','-y'): m.mw.bc.AbsorbingBoundary(o.face(s))
    for s in cu: m.mw.bc.ThinConductor(s,material=em.lib.COPPER,thickness=35e-6) if loss else m.mw.bc.PEC(s)
    for i,s in enumerate(F): m.mw.bc.LumpedPort(s,i+1,width=(pw/2 if i==0 else pw)*mm,height=h*mm,direction=(0,0,1),Z0=100 if i==0 else 50)
    d=m.mw.run_sweep(); G=d.scalar.grid; N=len(F); S=np.array([[np.asarray(G.S(i+1,j+1)) for j in range(N)] for i in range(N)])
    fd=d.field.find(freq=f[0]*1e9); fd.excite_port(1); top=air.face('+z')
    az=np.linspace(-90,90,181); ff=fd.farfield_2d((0,0,1),(0,1,0),top,(-90,90),181,syms=['Hx']) if False else None
    cp=fd.cutplane(.25*mm,z=1.5*mm); Z=dict(x=cp.x,y=cp.y,Ex=cp.Ex,Ey=cp.Ey,Hx=cp.Hx,Hy=cp.Hy); c2=fd.cutplane(.12*mm,z=-.25*mm)
    return dict(f=np.asarray(G.freq),S=S,t=time.time()-t0,ap=Z,sub=dict(x=c2.x,y=c2.y,Ez=c2.Ez),yc=yc,X=X,Y=Y)
if __name__=='__main__':
    v=json.load(open('col7_best.json')); p=dict(n=7,W=[3.4]*4,Lp=v[0],Lc=v[1],Ll=v[2],wl=v[4],yo=v[3])
    o=emb(p,f=(25.57,25.57,1)); print('t',o['t'],np.round(20*np.log10(abs(o['S'][:,:,0])),1)); pickle.dump(o,open('embed.pkl','wb'))
