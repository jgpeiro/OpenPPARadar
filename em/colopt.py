from column import *
from scipy.optimize import minimize
import warnings; warnings.filterwarnings('ignore')
lam0=299.792458
def elev(o,d,fr):
    """elevation pattern from the tangential field 1.5 mm above the board"""
    fd=d.field.find(freq=fr*1e9); fd.excite_port(1); cp=fd.cutplane(.2*mm,z=1.5*mm); Ey=np.nan_to_num(np.asarray(cp.Ey)); x,y=np.asarray(cp.x),np.asarray(cp.y); ax=0 if x[0,0]!=x[1,0] else 1
    a=Ey.mean(ax); yy=(y[0] if ax==0 else y[:,0])/mm; u=np.linspace(-.9,.9,721); k=2*np.pi*fr/lam0; dy=yy[1]-yy[0]
    q=np.abs(np.exp(1j*k*np.outer(u,yy))@a)**2*(1-u**2); D=abs(a.sum())**2*dy/(np.abs(a)**2).sum()/60.   # taper efficiency against 60 mm
    i=q.argmax(); hp=np.where(q>q[i]/2)[0]; l=i
    while l>0 and q[l-1]<=q[l]: l-=1
    r=i
    while r<len(q)-1 and q[r+1]<=q[r]: r+=1
    return dict(a=a,y=yy,u=u,q=q,eff=float(D),pk=float(np.degrees(np.arcsin(u[i]))),sll=float(10*np.log10(max(q[:l+1].max(),q[r:].max())/q[i])),bw=float(np.degrees(np.arcsin(u[hp].max())-np.arcsin(u[hp].min()))))
def mk(v,n=9,W=None): return dict(n=n,W=W or [3.4]*5,Lp=v[0],Lc=v[1],Ll=v[2],wl=v[4],yo=v[3])
if __name__=='__main__':
    n=0; best=[1e9]
    def cost(v):
        global n
        if not(2<v[0]<3.2 and 2<v[1]<3.2 and 2.8<v[2]<4.6 and .05<v[3]<1.3 and .15<v[4]<.7): return 50
        try: o,m,d,a=col(mk(v),(25.5,26.5,5),edge=.4,res=.28,keep=True)
        except Exception as e: print('fail',e); return 60
        s=20*np.log10(abs(o['S'])); e=[elev(o,d,fr) for fr in (25.75,26.0,26.25)]; c=np.maximum(s+16,-4).clip(-4).sum()*.5-10*np.mean([min(q['eff'],.95) for q in e])*2+.3*max(0,max(q['sll'] for q in e)+13); n+=1
        if c<best[0]: best[0]=c; print(n,round(c,2),np.round(v,3),np.round(s,1),[(round(q['eff'],2),round(q['pk'],1),round(q['sll'],1)) for q in e],round(o['t'],1),flush=True); json.dump(list(map(float,v)),open('col_best.json','w'))
        return c
    x0=np.array([2.6,2.6,3.6,.6,.25]); S=np.vstack([x0]+[x0+d for d in np.diag([.12,.12,.25,.25,.12])])
    minimize(cost,x0,method='Nelder-Mead',options=dict(maxfev=90,initial_simplex=S,xatol=.004,fatol=.05))
