from colopt import *
n_=7; FC=25.57; best=[1e9]; k_=[0]; W_=3.4
def cost(v):
    k_[0]+=1
    if not(2<v[0]<3.4 and 2<v[1]<3.6 and 2.8<v[2]<4.8 and .05<v[3]<min(1.45,v[1]/2-.12) and .15<v[4]<.8): return 80
    try: o,m,d,a=col(mk(v,n_,[W_]*4),(FC-.5,FC+.5,5),edge=.25,res=.33,keep=True)
    except Exception as e: print('fail',e); return 90
    s=20*np.log10(abs(o['S'])); e=[elev(o,d,f) for f in (FC-.25,FC,FC+.25)]; ef=np.array([q['eff'] for q in e]); sl=np.array([q['sll'] for q in e])
    c=np.maximum(s[1:4]+15,-3).sum()*.6+np.maximum(s[[0,4]]+9,0).sum()*.2-12*ef.min()-8*ef.mean()+.4*np.maximum(sl+16,0).sum()
    if c<best[0]: best[0]=c; print(k_[0],round(c,2),np.round(v,3),np.round(s,1),[(round(q['eff'],2),round(q['pk'],1),round(q['sll'],1)) for q in e],round(o['t'],1),flush=True); json.dump(list(map(float,v)),open('col7_best.json','w'))
    return c
if __name__=='__main__':
    x0=np.array([2.667,3.05,4.10,1.27,.25]) if len(sys.argv)<2 else np.array(json.load(open('col7_best.json'))); s=1 if len(sys.argv)<2 else .4
    S=np.vstack([x0]+[x0+d*s for d in np.diag([.08,-.08,-.15,-.12,.12])]); minimize(cost,x0,method='Nelder-Mead',options=dict(maxfev=78,initial_simplex=S,xatol=.003,fatol=.04))
