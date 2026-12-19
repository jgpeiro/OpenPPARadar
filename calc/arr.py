"""Azimuth patterns: 16 columns, 3-bit phase, Taylor taper, one-way and two-way; loss/phase-bit trade; Monte-Carlo errors"""
import numpy as np, json
from scipy.signal.windows import taylor
N=16; d=6.0; lam=299.792458/26; k=2*np.pi/lam; n=np.arange(N)-(N-1)/2
th=np.radians(np.linspace(-90,90,3601)); A=np.exp(1j*k*d*np.outer(np.sin(th),n)); el=np.cos(th)**1.3     # power pattern of a column in azimuth ~cos^1.3 (checked with FEM later)
w=taylor(N,4,25); w/=np.sqrt((w**2).sum()); eta=w.sum()**2/N
def quant(p,b,off=0): q=2*np.pi/2**b; return np.round((p+off)/q)*q
def pat(t0,b=None,rng=None,ea=0,ep=0,w=w,off=0):
    p=-k*d*n*np.sin(np.radians(t0)); p=quant(p,b,off) if b else p
    a=w*np.exp(1j*p)
    if rng is not None: a=a*10**(rng.normal(0,ea,N)/20)*np.exp(1j*np.radians(rng.normal(0,ep,N)))
    return np.abs(A@a)**2*el
def feat(P):
    i=P.argmax(); pk=P[i]; l=i
    while l>0 and P[l-1]<=P[l]: l-=1
    r=i
    while r<len(P)-1 and P[r+1]<=P[r]: r+=1
    h=np.where(P>pk/2)[0]; h=h[(h>=l)&(h<=r)]; D=np.degrees(th); s=max(P[:l+1].max() if l>0 else 0,P[r:].max() if r<len(P)-1 else 0); return D[i],D[h[-1]]-D[h[0]],10*np.log10(s/pk),10*np.log10(pk)
if __name__=='__main__':
    R=dict(eta=10*np.log10(eta),N=N,d=d,lam=lam); beams=np.arange(-45,46,1.0); ref=10*np.log10(N*eta)
    R['cut']={}
    for t0 in (0,20,45):
        P=pat(t0,3); R['cut'][t0]=feat(P); print(t0,'3 bit',np.round(feat(P),2),'ideal',np.round(feat(pat(t0)),2))
    for b in (1,2,3,4):
        g=[feat(pat(t,b)) for t in beams]; i=[feat(pat(t)) for t in beams]; L=[y[3]-x[3] for x,y in zip(g,i)]; two=[feat(pat(t,b)*pat(t,b)) for t in beams]
        R[f'b{b}']=dict(loss=float(np.mean(L)),lossmax=float(max(L)),point=float(np.sqrt(np.mean([(x[0]-y[0])**2 for x,y in zip(g,i)]))),pmax=float(max(abs(x[0]-y[0]) for x,y in zip(g,i))),sll=float(np.median([x[2] for x in g])),sllw=float(max(x[2] for x in g)),sll2=float(max(x[2] for x in two)),sll2m=float(np.median([x[2] for x in two]))); print(b,R[f'b{b}'])
    # free choice: one constant phase added to all columns before rounding; choose it per beam, for TX and RX together
    O=np.arange(16)/16*np.pi/4; o1=[];o2=[];same=[]; best={}
    for t in beams:
        q=[pat(t,3,off=o) for o in O]; f=[feat(x) for x in q]; o1.append(min(x[2] for x in f)); same.append(feat(q[0]*q[0])[2])
        z=min(((feat(q[i]*q[j])[2],i,j) for i in range(16) for j in range(i,16)),key=lambda v:v[0]); o2.append(z[0]); best[int(t)]=z[1:]
    R['off']=dict(one=float(np.median(o1)),onew=float(max(o1)),two=float(np.median(o2)),twow=float(max(o2)),samew=float(max(same)),samem=float(np.median(same))); print('offset',R['off']); np.save('offsets.npy',np.array([[t,*v] for t,v in best.items()]))
    rng=np.random.default_rng(1); mc=[]
    for q in range(400):
        t0=rng.uniform(-45,45); t0=round(t0); i,j=best[t0]; a=pat(t0,3,rng,.8,5,off=O[i]); b=pat(t0,3,rng,.8,5,off=O[j]); f=feat(a); g=feat(a*b); mc.append((f[2],g[2],f[0]-t0))
    mc=np.array(mc); R['mc']=dict(one=float(np.median(mc[:,0])),one95=float(np.percentile(mc[:,0],95)),two=float(np.median(mc[:,1])),two95=float(np.percentile(mc[:,1],95)),pt=float(mc[:,2].std())); print(R['mc'])
    # scan loss, width, squint
    R['scan']=[[float(t),*map(float,feat(pat(t))),float(feat(pat(t,3))[2])] for t in range(0,61,5)]
    R['squint']=float(np.degrees(np.arcsin(26/26.075*np.sin(np.radians(45)))-np.radians(45))); R['grating']=float(np.degrees(np.arcsin(lam/d-1))); print('squint 75 MHz',R['squint'],'grating-free to',R['grating'])
    R['nbeam']=len(np.arange(-np.sin(np.radians(45)),np.sin(np.radians(45))+.01,.886*lam/(N*d)*1.0)); print('beams',R['nbeam'],'eta',R['eta'])
    json.dump(R,open('array.json','w')); np.savez('array.npz',th=np.degrees(th),**{f'p{t}':pat(t,3) for t in (-45,-30,-15,0,15,30,45)},i0=pat(0),i45=pat(45),t30=pat(30,3)**2,w=w)
