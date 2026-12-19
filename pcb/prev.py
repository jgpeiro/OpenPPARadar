import json,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; import math
p=sys.argv[1]; z=[float(v) for v in sys.argv[2:6]] if len(sys.argv)>5 else None; O=json.load(open(f'/opt/k10/p/{p}/copper.json')); B=json.load(open(f'/opt/k10/p/{p}/bd.json')); C=json.load(open(f'/opt/k10/p/{p}/parts.json')); W=max(x for x,_ in B['outline']); H=max(y for _,y in B['outline']); z=z or [0,0,W,H]; k=26/(z[2]-z[0]); f,a=plt.subplots(figsize=(26,26*(z[3]-z[1])/(z[2]-z[0]))); NL=B['layers']; col={0:'#d33',NL-1:'#8cf'}
for l in (NL-1,0):
    for o in O:
        if o['l']==l and o['ref']!='via':
            for q in o['p']: a.fill(*zip(*q),fc=col[l],alpha=.8 if l==0 else .4)
for e in B['keep']:
    for q in e['poly']: q=q+[q[0]]; a.plot(*zip(*q),'g-',lw=.8)
for o in O:
    if o['th'] and o['l']==0: a.plot(o['x'],o['y'],'k.',ms=3)
for q in B.get('fence',[]): a.plot(*zip(*q['p']),'m:',lw=.6)
for r,(x,y,g) in B['place'].items():
    b=C[r]['box']; t=math.radians(g); q=[(x+u*math.cos(t)+v*math.sin(t),y-u*math.sin(t)+v*math.cos(t)) for u,v in ((b[0],b[1]),(b[2],b[1]),(b[2],b[3]),(b[0],b[3]),(b[0],b[1]))]
    if r[:2] not in('PS','TL','AN','DI','WD'): a.plot(*zip(*q),'k-',lw=.6); z[0]<x<z[2] and z[1]<y<z[3] and a.text(x,y,r,fontsize=max(5,min(9,.55*k/2)),ha='center',va='center',color='b')
if len(sys.argv)>6:
    T=json.load(open(f'/opt/k10/p/{p}/tracks.json')); cl={0:'#900',1:'#a60',2:'#080',3:'#0a0' if NL==6 else '#06c'}
    for t in T:
        if t['t']=='t': a.plot(*zip(*t['p']),'-',color=cl.get(t['l'],'k'),lw=t["w"]*k*72*.95)
        else: a.plot(t['x'],t['y'],'o',color='k',ms=.45*k*2.2/2)
a.set_xlim(z[0],z[2]); a.set_ylim(z[3],z[1]); a.set_aspect('equal'); plt.tight_layout(); plt.savefig('/tmp/prev.png',dpi=72)
