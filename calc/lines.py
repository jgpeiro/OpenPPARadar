import numpy as np
from fd2d import *
from scipy.optimize import brentq
c=C0; f0=26e9; lam=c/f0*1e3
def line(h,er,td,t=.030,rq=2.0e-6):
    """rq: rms copper roughness at the dielectric side (ED foil)"""
    z=lambda Z:brentq(lambda w:micro(w,h,er,t)['Z']-Z,.06,4,xtol=2e-3); out={}
    for Z in (35.36,50,70.7,100):
        w=z(Z); e=micro(w,h,er,t)['ee']
        ad=8.686*np.pi/(c/f0)*er/np.sqrt(e)*(e-1)/(er-1)*td
        # conductor loss by incremental inductance (Wheeler): all metal walls recede by skin depth/2
        mu=4e-7*np.pi; s=5.8e7; Rs=np.sqrt(np.pi*f0*mu/s); ds=1/(Rs*s); K=1+2/np.pi*np.arctan(1.4*(rq/ds)**2)
        d=2e-3; Z1=micro(w,h,1.0,t)['Z']; Z2=solve(h+d,1.0,t-d,[(-w/2+d/2,w/2-d/2)],[1.0])['Z']; dL=(Z2-Z1)/c/(d/2*1e-3)/mu   # 1/m^2 per recession of d/2 on every face
        a=8.686*Rs*dL/(2*Z)*1.0
        out[Z]=dict(w=w,ee=e,lg=lam/np.sqrt(e),ad=ad/1e3,ac=a/1e3,a=(ad+a*K)/1e3,K=K)
    return out
if __name__=='__main__':
    print('lam',lam)
    for h in (.203,.305,.508):
        for Z,q in line(h,3.55,.0027).items(): print(h,Z,{k:round(float(v),4) for k,v in q.items()})
