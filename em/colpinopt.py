from colpin import *
from iso import iso
from scipy.optimize import least_squares
x0=np.array([.6,.5,.65,1.5,1.0,1.0]); best=[1e9]; n=[0]        # ra2, ra5, wm, lm, yo, scale of all column lengths
def P_(k): q=dict(P7); [q.__setitem__(a,P7[a]*k) for a in ('Lp','Lc','Ll')]; return q
def res(u):
    v=x0*u; n[0]+=1
    try: o=iso(colpin,P_(v[5]),[v[0],v[1],.25,v[2],v[3],v[4]],f=(25.07,26.07,5))
    except Exception as e: print('fail',str(e)[:60],flush=True); return np.full(10,1.)
    S=o['S']*np.array([.4,1,1,1,.4]); c=np.r_[S.real,S.imag]*3; s=float((c**2).sum())
    if s<best[0]: best[0]=s; print(n[0],round(s,3),np.round(v,3),db(o['S']),round(o['t']),flush=True); json.dump(list(map(float,v)),open('colpin_best.json','w'))
    return c
least_squares(res,np.ones(6),bounds=([.6,.6,.55,.25,.6,.97],[1.5,1.6,1.6,1.5,1.35,1.03]),diff_step=[.06,.06,.06,.06,.04,.004],x_scale=[.1,.1,.1,.1,.1,.01],max_nfev=6)
