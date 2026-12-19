from colopt import *
v=json.load(open('col_best.json')); W=[3.4]*5
p=dict(n=3,W=W,Lp=v[0],Lc=v[1],Ll=v[2],wl=v[4],yo=v[3])
for e,r in ((.4,.28),(.25,.25),(.16,.25),(.10,.25),(.07,.28)):
    try: o=col(p,(25,28,7),edge=e,res=r)
    except Exception as x: print(x); break
    b=1/np.abs(o['S']); f=np.linspace(25,28,601); 
    # resonance: zero of the phase of the input admittance de-embedded by maximum real part
    Y=(1-o['S'])/(1+o['S'])/50; g=np.interp(f,o['f']/1e9,20*np.log10(abs(o['S']))); print(e,r,round(o['t']),'s',np.round(20*np.log10(abs(o['S'])),1),'min at %.2f'%f[g.argmin()],np.round(np.angle(o['S'],deg=1)),flush=True)
