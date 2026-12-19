from bit import *
from scipy.optimize import least_squares
v0=np.array([1.718,1.762,.188,1.098,.633,.475]) if len(sys.argv)<2 else np.array(json.load(open('bit_best.json')))
best=[1e9]
def res(u):
    v=v0*u
    o=run(v,f=(25.5,26.5,3),edge=.14); r=rep(o); a,b=embed(o,1)[0],embed(o,0)[0]
    c=np.concatenate([(abs(r['dphi'])-90)/4,abs(a[:,0,0])*12,abs(b[:,0,0])*12,(r['on']-r['off'])*.8]); s=float((c**2).sum())
    if s<best[0]: best[0]=s; print(round(s,2),np.round(v,3),{k:np.round(x,1).tolist() for k,x in r.items()},flush=True); json.dump(list(map(float,v)),open('bit_best.json','w'))
    return c
least_squares(res,np.ones(6),bounds=([.7,.7,.75,.5,.6,.4],[1.35,1.35,1.8,2.2,1.5,2.5]),diff_step=.03,x_scale=.1,max_nfev=9,xtol=1e-3,ftol=1e-3)
