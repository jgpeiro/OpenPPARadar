"""2-D quasi-static finite-volume solver for (coupled) microstrip in a shielded box.
Units mm. Returns Z0, eeff and the potential. Solved twice (with / without dielectric)."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
E0=8.8541878128e-12; C0=299792458.0
def axis(pts,hmin,hmax,g=1.18):
    """graded axis: fine near every breakpoint"""
    pts=sorted(set(np.round(pts,9))); out=[pts[0]]
    for a,b in zip(pts[:-1],pts[1:]):
        L=b-a; h=[];s=0;x=hmin
        while s<L/2: h.append(min(x,hmax)); s+=h[-1]; x*=g
        h=np.array(h)*(L/2)/s
        seg=np.concatenate([h,h[::-1]]); out+=list(a+np.cumsum(seg))
        out[-1]=b
    return np.array(out)
def solve(h,er,t,strips,v,wbox=None,hair=None,hmin=0.012,hmax=0.35):
    """strips: list of (x0,x1); v: potentials"""
    xm=max(abs(x) for s in strips for x in s); wbox=wbox or 2*(xm+9*h); hair=hair or 9*h
    xs=axis([-wbox/2,wbox/2]+[x for s in strips for x in s],hmin,hmax)
    ys=axis([0,h,h+t,h+hair],hmin,hmax)
    nx,ny=len(xs),len(ys); X,Y=np.meshgrid(xs,ys,indexing='ij')
    fix=np.zeros((nx,ny),bool); val=np.zeros((nx,ny))
    fix[0]=fix[-1]=True; fix[:,0]=fix[:,-1]=True
    for (a,b),vv in zip(strips,v):
        m=(X>=a-1e-9)&(X<=b+1e-9)&(Y>=h-1e-9)&(Y<=h+t+1e-9); fix|=m; val[m]=vv
    dx,dy=np.diff(xs),np.diff(ys); yc=(ys[:-1]+ys[1:])/2
    def run(er):
        ec=np.where(yc<h,er,1.0)                       # eps per cell row
        # x-links at (i+1/2,j): half cells above and below
        eh=np.zeros(ny); eh[:-1]+=ec*dy/2; eh[1:]+=ec*dy/2
        gx=(1/dx)[:,None]*eh[None,:]
        wx=np.zeros(nx); wx[:-1]+=dx/2; wx[1:]+=dx/2
        gy=wx[:,None]*(ec/dy)[None,:]
        idx=np.arange(nx*ny).reshape(nx,ny)
        r=[idx[:-1].ravel(),idx[:,:-1].ravel()]; c=[idx[1:].ravel(),idx[:,1:].ravel()]; g=[gx.ravel(),gy.ravel()]
        r,c,g=map(np.concatenate,(r,c,g)); n=nx*ny
        A=sp.coo_matrix((-g,(r,c)),(n,n)); A=A+A.T; A=(A-sp.diags(np.asarray(A.sum(1)).ravel())).tocsr()
        f=fix.ravel(); V=val.ravel().copy(); u=~f
        V[u]=sl.spsolve(A[u][:,u].tocsc(),-A[u][:,f]@V[f])
        W=0.5*V@(A@V)*E0
        return V.reshape(nx,ny),W
    V,W=run(er); V0,W0=run(1.0)
    n=sum(1 for q in v if q); C=2*W/n; Ca=2*W0/n     # per strip, |v|=1
    ee=C/Ca; Z=1/(C0*np.sqrt(C*Ca))
    return dict(Z=Z,ee=ee,x=xs,y=ys,V=V)
def micro(w,h,er,t): return solve(h,er,t,[(-w/2,w/2)],[1.0])
def coupled(w,s,h,er,t):
    st=[(-s/2-w,-s/2),(s/2,s/2+w)]
    return solve(h,er,t,st,[1,1]),solve(h,er,t,st,[1,-1])
def hj(w,h,er,t=0):
    """Hammerstad-Jensen reference, with thickness correction"""
    u=w/h
    if t:
        T=t/h; du1=T/np.pi*np.log(1+4*np.e/(T*(1/np.tanh(np.sqrt(6.517*u)))**2)); dur=du1*(1+1/np.cosh(np.sqrt(er-1)))/2
        u1=u+du1; ur=u+dur
    else: u1=ur=u
    z01=lambda u:376.73/(2*np.pi)*np.log((6+(2*np.pi-6)*np.exp(-(30.666/u)**0.7528))/u+np.sqrt(1+4/u**2))
    def eef(u):
        a=1+np.log((u**4+(u/52)**2)/(u**4+0.432))/49+np.log(1+(u/18.1)**3)/18.7
        b=0.564*((er-0.9)/(er+3))**0.053
        return (er+1)/2+(er-1)/2*(1+10/u)**(-a*b)
    ee=eef(ur)*(z01(u1)/z01(ur))**2
    return z01(ur)/np.sqrt(eef(ur)),ee
if __name__=='__main__':
    for w in (0.6,1.1,2.0):
        r=micro(w,0.508,3.55,0.035); print(w,round(r['Z'],2),round(r['ee'],3),'HJ',np.round(hj(w,0.508,3.55,0.035),3),r['V'].shape)
    r=micro(1.1,0.508,3.55,0.035); r2=solve(0.508,3.55,0.035,[(-.55,.55)],[1.0],hmin=.006,hmax=.2); print('mesh conv',r['Z'],r2['Z'])
