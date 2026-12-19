from oe_var import *
X16=[(i-7.5)*6 for i in range(16)]; DM=[-51.,51.]
W8=dict(z=6.,t=3.5,er=2.8); CFG={'plain':dict(g=10.),'abs':V['abs5'],'winabs':V['winabs']}
T=json.load(open('../calc/taper.json'))['p']; w=np.sqrt(np.repeat(np.array(T[::-1]+T)/sum(T)/4,2)); beams=np.unique(np.round(np.degrees(np.arcsin(np.linspace(-np.sin(np.radians(45)),np.sin(np.radians(45)),21)))))
def bexc(t): d=-np.array(X16)*1e-3*np.sin(np.radians(t))/299792458.; d-=d.min(); return {i:(float(w[i]),float(d[i])) for i in range(16)}
if __name__=='__main__':
    for a in sys.argv[1:]:
        c,e=a.split(':'); ex={int(e[1:]):(1.,0.)} if e[0]=='c' else bexc(float(e[1:]))
        o=run(f'F_{c}_{e}',X16,dummy=DM,exc=ex,fine=.18,coarse=.55,nz=4,threads=2,verbose=True,end=1e-3,side=True,**CFG[c]); o['cfg']=c; print('>>',a,'t %.0f'%o['t'],flush=True)
