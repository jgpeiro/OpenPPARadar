import numpy as np, json, arr
from scipy.ndimage import maximum_filter
Y=json.load(open('system.json')); W=Y['wave']; A=json.load(open('array.json')); G=json.load(open('../em/gain.json')); lam=299792458/26e9; c=299792458.
offs={int(a[0]):a[1:] for a in np.load('offsets.npy')}; OO=np.arange(16)/16*np.pi/4
rng=np.random.default_rng(7); fs,Ns,Nc,Tc=W['fs'],W['Ns'],W['Nc'],W['Tc']; B=150e6; S=B/W['Ta']
u=np.linspace(-np.sin(np.radians(45)),np.sin(np.radians(45)),21); beams=np.degrees(np.arcsin(u)); D=np.degrees(arr.th)
def two(t0):                                                      # two-way power pattern relative to the broadside peak, hardware errors included
    i,j=offs[int(round(t0))].astype(int); r=lambda:dict(rng=rng,ea=.8,ep=5); ref=10**(np.log10(16*arr.eta)*2); return arr.pat(t0,3,off=OO[i],**r())*arr.pat(t0,3,off=OO[j],**r())/ref
PT=[two(t) for t in beams]
T=[('Person',120.,10.,1.2,1.),('Car',260.,-25.,-14.,10.),('Small drone',90.,32.,0.,.01),('Van',390.,4.,8.,20.),('Person 2',310.,-8.,-.9,1.)]
clut=[(rng.uniform(30,420),rng.uniform(-50,50),0.,10**(rng.normal(-12,5)/10)) for _ in range(70)]+[(345.+.3*k,a,0.,3.) for k,a in enumerate(np.linspace(14,30,14))]      # scattered ground echoes and a wall
T2=[(r,a,v,s) for _,r,a,v,s in T]
n=np.arange(Ns)/fs; m=np.arange(Nc)*Tc; Lin=lambda x:10**(x/10)
# signal-to-noise per raw sample for 0 dBsm at 100 m
s100=Y['range']['Person']['snr100']+Y['Lsum']-1.5-Y['Lleak']-10*np.log10(Ns*Nc)
def beam(k):
    x=(rng.normal(size=(Nc,Ns))+1j*rng.normal(size=(Nc,Ns)))/np.sqrt(2)
    for r,a,v,s in T2+clut:
        g=np.interp(a,D,PT[k]); p=Lin(s100)*s*(100/r)**4*g*10**(-.3*r/1e4); ph=rng.uniform(0,2*np.pi)
        x+=np.sqrt(p)*np.exp(1j*ph)*np.exp(2j*np.pi*(2*v/lam)*m)[:,None]*np.exp(2j*np.pi*(S*2*r/c)*n)[None,:]
    w=np.hanning(Ns+2)[1:-1]; q=np.hanning(Nc+2)[1:-1]; X=np.fft.fft(x*w,axis=1)[:,:Ns//2-1]/np.sqrt((w**2).sum()); X=np.fft.fftshift(np.fft.fft(X*q[:,None],axis=0),axes=0)/np.sqrt((q**2).sum()); return 10*np.log10(abs(X)**2+1e-12)
RD=np.array([beam(k) for k in range(21)]); R_=np.arange(Ns//2-1)*fs/Ns*c/2/S; V=np.fft.fftshift(np.fft.fftfreq(Nc,Tc))*lam/2
det=[]; thr=14.5
M=maximum_filter(RD,size=(5,5,5)); K=np.argwhere((RD==M)&(RD>thr))
for k,iv,ir in K:
    # angle from neighbouring beams, parabola in dB over sin(angle)
    if 0<k<20: a,b,c_=RD[k-1:k+2,iv,ir]; dl=.5*(a-c_)/(a-2*b+c_); uu=u[k]+np.clip(dl,-.6,.6)*(u[1]-u[0])
    else: uu=u[k]
    det.append((R_[ir],float(np.degrees(np.arcsin(uu))),V[iv],RD[k,iv,ir]))
det=np.array(det); out=[]
for nm,r,a,v,s in T:
    d=det[np.argmin(((det[:,0]-r)/1.5)**2+((det[:,1]-a)/4)**2+((det[:,2]-v)/1.)**2)]; out.append((nm,r,a,v,*map(float,d))); print(nm,(r,a,v),'->',np.round(d,2))
mov=det[abs(det[:,2])>.5]; print(len(det),'detections',len(mov),'moving'); print(np.round(mov,1))
json.dump(dict(t=out,n=len(det),mov=mov.tolist()),open('scene.json','w')); k=int(abs(beams-10).argmin()); np.savez('scene.npz',ppi=RD.max(1),beams=beams,R=R_,V=V,rd=RD[k],k=k,det=det); print('beam',beams[k],'floor',np.median(RD))
