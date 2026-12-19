"""Power density in front of the transmit array: every patch is a small source, summed with its true distance.
Scaled so that the far field gives the EIRP of the link budget. Steady beam, full power, no losses in air"""
import json,numpy as np
Y=json.load(open('system.json')); T=json.load(open('taper.json'))['p']; Lp,Lc,Ll,yo,wl=json.load(open('../em/col7_best.json')); G=json.load(open('../em/gain.json'))
lam=299.792458/26; k=2*np.pi/lam; w=np.sqrt(np.repeat(np.array(T[::-1]+T),2)); w/=np.linalg.norm(w); xs=(np.arange(16)-7.5)*6; d=Lp+Ll; yc=np.r_[[-(Lc-Lp)/2-i*d for i in (3,2,1)],0,[(Lc-Lp)/2+i*d for i in (1,2,3)]]; q=G['exp']/2
def S(x,y,z,t=0.):
    """W/m2 at points in mm"""
    E=0; st=np.sin(np.radians(t)); x,y,z=np.broadcast_arrays(*map(np.asarray,(x,y,z)))
    for a,xm in zip(w,xs):
        for yn in yc: r=np.sqrt((x-xm)**2+(y-yn)**2+z**2); E=E+a*np.exp(-1j*(k*r+k*xm*st))*np.clip(z/r,0,1)**q/r
    return Y['EIRPw']/(4*np.pi)*abs(E/(w.sum()*7))**2*1e6
if __name__=='__main__':
    R={}; z=np.geomspace(20,3000,700)
    for t in (0,45):
        # strongest point in the whole plane at each distance from the board
        rr=[]
        for v in z:
            c=v*np.tan(np.radians(t)); h=max(60,.12*v+50); X,Yy=np.meshgrid(np.linspace(c-h,c+h,61),np.linspace(-h*.8,h*.8,33)); rr.append(S(X,Yy,v,t).max())
        rr=np.array(rr); lim=lambda L:float(z[np.nonzero(rr>L)[0][-1]]) if (rr>L).any() else 0.; R[t]=dict(max=float(rr.max()),zmax=float(z[rr.argmax()]),d10=lim(10.),d31=lim(55/26**.177),S500=float(np.interp(500,z,rr)),S1000=float(np.interp(1000,z,rr))); np.savez(f'near_{t}.npz',z=z,s=rr,far=Y['EIRPw']/(4*np.pi*(z*1e-3)**2)); print(t,R[t])
    # power through a plane close to the board must equal the radiated power
    u=np.arange(-400,400,1.5); X,Yy=np.meshgrid(u,u); P=S(X,Yy,30.)*1.; r=1; print('power through the plane at 30 mm: %.0f mW, budget %.0f mW'%(P.sum()*1.5e-3**2*1e3,10**(Y['Prad']/10)),'mean over 4 cm2 at 20 mm %.1f'%S(*np.meshgrid(np.linspace(-10,10,15),np.linspace(-10,10,15)),20.).mean())
    X,Z=np.meshgrid(np.arange(-500,501,4.),np.arange(4,1201,4.)); np.savez('near_map.npz',x=X[0],z=Z[:,0],s0=S(X,0.,Z,0.),s45=S(X,0.,Z,45.)); json.dump(R,open('near.json','w'))
