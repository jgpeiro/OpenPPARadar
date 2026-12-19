"""Supply drop on the finished copper: 2D sheets joined by the plated holes. Every diode conducting, transmitter on"""
import json,numpy as np,cv2,scipy.sparse as sp,scipy.sparse.linalg as sl,pickle,sys
from scipy.sparse.csgraph import connected_components as cc
class Brd:
    def __init__(s,p,W,H,z,g=.1):
        s.D=json.load(open(f'/opt/k10/p/{p}/final.json')); s.g=g; s.W,s.H=int(round(W/g)),int(round(H/g)); s.z=z; s.N=len(z); s.RS=[.0172e-3/35e-3 if l in(0,s.N-1) else .0172e-3/17e-3 for l in range(s.N)]
    def ras(s,net,l,flt=lambda o:True):
        m=np.zeros((s.H,s.W),np.uint8); g=s.g
        for o in s.D['cu']:
            if o['net']==net and o['l']==l and flt(o):
                for p in o['p']:
                    a=np.array(p[0]); x0,y0=max(0,int(a[:,0].min()/g)-2),max(0,int(a[:,1].min()/g)-2); x1,y1=min(s.W,int(a[:,0].max()/g)+3),min(s.H,int(a[:,1].max()/g)+3); q=np.zeros((y1-y0,x1-x0),np.uint8)
                    if not q.size: continue
                    f=lambda c:np.round(((np.array(c)-[x0*g,y0*g])/g-.5)*16).astype(np.int32); cv2.fillPoly(q,[f(p[0])],1,shift=4); [cv2.fillPoly(q,[f(h)],0,shift=4) for h in p[1:]]; m[y0:y1,x0:x1]|=q
        return m
    def solve(s,net,src,loads,it=False):
        M=[s.ras(net,l) for l in range(s.N)]; idx=-np.ones((s.N,s.H,s.W),np.int64); n=0; g=s.g
        for l in range(s.N): k=M[l]>0; idx[l][k]=np.arange(n,n+k.sum()); n+=int(k.sum())
        R=[];C=[];G=[]; vi=[]
        for l in range(s.N):
            for a,b in ((idx[l][:,:-1],idx[l][:,1:]),(idx[l][:-1],idx[l][1:])): k=(a>=0)&(b>=0); R.append(a[k]);C.append(b[k]);G.append(np.full(k.sum(),1/s.RS[l]))
        for x,y,dr,nn in s.D['via']:
            if nn!=net: continue
            j,i=min(s.H-1,int(y/g)),min(s.W-1,int(x/g)); ly=[l for l in range(s.N) if idx[l][j,i]>=0]; A=np.pi*dr*.02
            for a,b in zip(ly[:-1],ly[1:]): R.append([idx[a][j,i]]);C.append([idx[b][j,i]]);G.append([A/(.0172e-3*(s.z[b]-s.z[a]))]); vi.append((x,y,idx[a][j,i],idx[b][j,i],G[-1][0],dr))
        R,C,G=map(np.concatenate,(R,C,G)); A=sp.coo_matrix((-G,(R,C)),(n,n)); A=A+A.T; A=(A-sp.diags(np.asarray(A.sum(1)).ravel())).tocsr(); b=np.zeros(n); fix=np.zeros(n,bool)
        def cells(q): r,p=q.split('.'); k=(s.ras(net,0,lambda o:o['ref']==r and o['pad']==p)>0)&(idx[0]>=0); return idx[0][k]
        for q in src: c=cells(q); assert len(c),q; fix[c]=True
        for q,i in loads.items(): c=cells(q); assert len(c),q; b[c]-=i/len(c)
        nc,lab=cc(A); ok=np.isin(lab,np.unique(lab[fix])); u=~fix&ok; v=np.zeros(n); B=A[u][:,u]
        if it: v[u],e=sl.cg(B,b[u],rtol=1e-7,maxiter=40000,M=sp.diags(1/B.diagonal())); assert e==0
        else: v[u]=sl.spsolve(B.tocsc(),b[u])
        assert all(ok[cells(q)].all() for q in loads)
        J=[];V=[]
        for l in range(s.N):
            f=np.full((s.H,s.W),np.nan); k=idx[l]>=0; f[k]=v[idx[l][k]]; gx=np.diff(f,axis=1,append=np.nan); gy=np.diff(f,axis=0,append=np.nan); J.append(np.hypot(np.nan_to_num(gx),np.nan_to_num(gy))/s.RS[l]/g); V.append(f.astype(np.float32))
        iv=sorted(((abs(v[a]-v[b_])*G_,round(x,1),round(y,1),dr) for x,y,a,b_,G_,dr in vi),reverse=True)
        return {q:round(float(v[cells(q)].mean()*1e3),1) for q in loads},V,J,iv[:4]
def rep(o): d,V,J,iv=o; return dict(drop=d,worst=min(d.values()) if min(d.values())<0 else max(d.values()),jmax=[round(float(np.percentile(j[j>0],99.8)),1) if (j>0).any() else 0 for j in J],via=[round(float(iv[0][0]),2)]+list(iv[0][1:]) if iv else None)
if __name__=='__main__':
    R={}; B=Brd('core',156,92,[0,.22,1.35,1.57]); sp_=lambda r,ps,i:{f'{r}.{p}':i/len(ps) for p in ps}
    DI=.96                                             # one array with all 96 diodes conducting
    L={'+12V':(['D601.1'],{'U601.3':.39,'U602.3':.25,'U603.3':.67,**sp_('U606',(1,2),.02)}),
       '+6V0':(['L610.2'],{**sp_('U604',(1,2,3,4),.35),**sp_('U605',(1,2,3,4),.32)}),
       '+5V':(['L620.2'],{**sp_('J501',(2,4,6,8,10,12),.4),'U607.1':.03,'U609.3':.07}),
       '+3V3':(['L630.2'],{**sp_('J503',(1,3,5),DI),**sp_('J504',(1,3,5),DI),**sp_('U402',(10,19,28,37),.03),'U608.1':.1}),
       '+5V5_PA':(['U604.10','U604.11','U604.12'],{'R205.2':.35}),'Net-(Q201-D)':(['Q201.3'],{'U201.20':.35}),'+5V_RF':(['U605.10','U605.11','U605.12'],{'U104.20':.1,'U104.4':.1,'U207.19':.1,'U303.8':.016})}
    for n,(a,b) in L.items():
        o=B.solve(n,a,b); R[n]=rep(o); print(n,R[n],flush=True)
        if n=='+3V3': pickle.dump((o[1],o[2]),open('dc_core33.pkl','wb'))
        if n=='+12V': pickle.dump((o[1],o[2]),open('dc_core12.pkl','wb'))
    A=Brd('array',124,80,[0,.24,.37,.5,.63,1.18]); o=A.solve('+3V3',['J2.1','J2.3','J2.5'],{f'U{2*j+2}.20':DI/6 for j in range(6)}); R['array +3V3']=rep(o); print('array',R['array +3V3']); pickle.dump((o[1],o[2]),open('dc_arr33.pkl','wb'))
    json.dump(R,open('dcir.json','w'))
