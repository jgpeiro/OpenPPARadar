"""Heat flow in the finished boards: finite volumes with the real copper of every layer"""
import json,numpy as np,cv2,pickle,sys,scipy.sparse as sp
class Th:
    def __init__(s,p,W,H,t,kd,LY,g=.4):
        s.D=json.load(open(f'/opt/k10/p/{p}/final.json')); s.g=g; s.W,s.H=int(W/g),int(H/g); s.t=t; nz=s.nz=len(t); f=.1; cov=[]
        for l in range(len(LY)):
            m=np.zeros((int(H/f),int(W/f)),np.uint8)
            for o in s.D['cu']:
                if o['l']!=l: continue
                for q in o['p']:
                    P=[np.round((np.array(c)/f-.5)*16).astype(np.int32) for c in q]
                    if len(P)>1: n=np.zeros_like(m); cv2.fillPoly(n,[P[0]],1,shift=4); [cv2.fillPoly(n,[c],0,shift=4) for c in P[1:]]; m|=n
                    else: cv2.fillPoly(m,[P[0]],1,shift=4)
            cov.append(cv2.resize(m.astype(np.float32),(s.W,s.H),interpolation=cv2.INTER_AREA))
        s.kx=np.zeros((nz,s.H,s.W))
        for z in range(nz): s.kx[z]=kd[z] or .3
        for l,z in enumerate(LY): s.kx[z]=.3+390*cov[l]
        s.kz=s.kx.copy(); va=np.zeros((s.H,s.W))
        for x,y,d,_ in s.D['via']: va[min(s.H-1,int(y/g)),min(s.W-1,int(x/g))]+=np.pi*d*.02/(g*g)
        for z in range(nz):
            if z not in LY: s.kz[z]=kd[z]+390*va
        s.X,s.Y=np.meshgrid((np.arange(s.W)+.5)*g,(np.arange(s.H)+.5)*g)
    def mask(s,r):
        m=np.zeros((s.H,s.W),bool)
        for o in s.D['cu']:
            if o['ref']==r and o['l']==0 and o['kind']=='pad': q=np.array(o['p'][0][0]); m|=(s.X>q[:,0].min()-s.g/2)&(s.X<q[:,0].max()+s.g/2)&(s.Y>q[:,1].min()-s.g/2)&(s.Y<q[:,1].max()+s.g/2)
        assert m.any(),r; return m
    def run(s,P,T0=40.,ht=10.,hb=10.,pads=()):
        """ht, hb: air and radiation on both faces, W/m2K. pads: (box, h, temperature) contacts on the lower side"""
        g,nz,H,W,t=s.g,s.nz,s.H,s.W,s.t; Q=np.zeros((nz,H,W))
        for r,w in P.items(): m=s.mask(r); Q[0][m]+=w/m.sum()
        a=g*g*1e-6; gz=np.array([a/(t[z]*1e-3/2/s.kz[z]+t[z+1]*1e-3/2/s.kz[z+1]) for z in range(nz-1)]); gx=np.array([2*s.kx[z][:,:-1]*s.kx[z][:,1:]/(s.kx[z][:,:-1]+s.kx[z][:,1:])*t[z]*1e-3 for z in range(nz)]); gy=np.array([2*s.kx[z][:-1]*s.kx[z][1:]/(s.kx[z][:-1]+s.kx[z][1:])*t[z]*1e-3 for z in range(nz)])
        n=nz*H*W; I=np.arange(n).reshape(nz,H,W); R=[];C=[];V=[]
        for A,B,G in ((I[:-1],I[1:],gz),(I[:,:,:-1],I[:,:,1:],gx),(I[:,:-1],I[:,1:],gy)): R.append(A.ravel());C.append(B.ravel());V.append(G.ravel())
        R,C,V=map(np.concatenate,(R,C,V)); M=sp.coo_matrix((-V,(R,C)),(n,n)); M=M+M.T; dg=-np.asarray(M.sum(1)).ravel(); q=Q.ravel().copy(); dg[I[0].ravel()]+=ht*a; b_=np.full((H,W),hb*a); dT=np.zeros((H,W))
        for (x0,y0,x1,y1),h,Tc in pads: k=(s.X>x0)&(s.X<x1)&(s.Y>y0)&(s.Y<y1); b_[k]+=h*a; q[I[-1][k]]+=h*a*(Tc-T0)
        dg[I[-1].ravel()]+=b_.ravel(); M=(M+sp.diags(dg)).tocsr(); from scipy.sparse.linalg import cg; T,i=cg(M,q,rtol=1e-6,maxiter=30000,M=sp.diags(1/dg)); assert i==0; T=T.reshape(nz,H,W)+T0
        return T,{r:round(float(T[0][s.mask(r)].max()),1) for r in P}
PC=dict(U201=1.9,U104=1.0,U207=.5,U604=.18,U605=.33,U606=.03,U402=.12,U401=.1,U303=.16,U101=.12,U301=.05,U601=.45,L610=.15,U602=.28,L620=.1,U603=.7,L630=.25,D601=.55,J501=2.,Q201=.01,R205=.01)
if __name__=='__main__':
    O={}; C=Th('core',156,92,[.035,.203,.017,.93,.017,.2,.035],[0,.71,0,.35,0,.35,0],[0,2,4,6]); pw=sum(PC.values())
    for n,k in (('still',dict()),('pad',dict(pads=[((8,55,56,74),2500.,45.)])),('fan',dict(ht=30.,hb=25.))):
        T,d=C.run(PC,**k); O[n]=dict(T=d,max=round(float(T[0].max()),1),mean=round(float(T[0].mean()),1)); print(n,'%.2f W'%pw,O[n],flush=True); pickle.dump((T[0],T[-1]),open(f'th_core_{n}.pkl','wb'))
    A=Th('array',124,80,[.035,.203,.018,.10,.018,.10,.018,.10,.018,.508,.035],[0,.71,0,.35,0,.35,0,.35,0,.71,0],[0,2,4,6,8,10]); J=json.load(open('/opt/k10/p/array/parts.json')); PA={}
    f=1.                                               # all 96 diodes on: the hottest beam that can exist
    for r,c in J.items():
        if c['value'].startswith('MADP'): PA[r]=.0133*f
        if c['value']=='169': PA[r]=.0169*f
    for j in range(6): PA[f'U{2*j+2}']=.16*.1*f+.01
    PA['DIV1']=.12; print('array W %.2f'%sum(PA.values()),len(PA))
    for n,k in (('closed',dict(ht=4.,hb=10.)),):
        T,d=A.run(PA,**k); O['array']=dict(P=sum(PA.values()),max=round(float(T[0].max()),1),mean=round(float(T[0].mean()),1),diode=max(v for r,v in d.items() if r[0]=='D' and r!='DIV1')); print(O['array'],flush=True); pickle.dump((T[0],T[-1]),open('th_array.pkl','wb'))
    json.dump(dict(O,P=PC,total=pw),open('thermal.json','w'))
