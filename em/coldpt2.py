from coldpt import *; import pickle
if __name__=='__main__':
    for t in ('180','90','45'):
        o=iso(job,t); S=o['S']; a,b,c,d_=S[:,:4,:4],S[:,:4,4:],S[:,4:,:4],S[:,4:,4:]; R=[]
        for ph in range(0,360,30):
            g=np.eye(2)*.4*np.exp(1j*np.radians(ph)); T=a+b@g@np.linalg.solve(np.eye(2)-d_@g,c); r=rep(dict(o,S=T)); R.append((abs(r['dphi'][1]),-r['on'][1],-r['off'][1],r['rl'][1]))
        R=np.array(R); print(t,'step',R[:,0].min().round(1),R[:,0].max().round(1),'loss on',R[:,1].max().round(2),'off',R[:,2].max().round(2),'rl',R[:,3].max().round(1),flush=True)
