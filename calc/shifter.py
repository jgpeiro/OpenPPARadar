"""3-bit reflection phase shifter: branch-line hybrid + two PIN diode loads per bit. Circuit model with line loss."""
import numpy as np, json
from scipy.optimize import differential_evolution
from lines import line
c=299792458.; f0=26e9; h=.203
L={z:q for z,q in line(h,3.55,.0027).items()}
Zs=np.array(sorted(L)); EE=np.array([L[z]['ee'] for z in Zs]); AL=np.array([L[z]['a'] for z in Zs]); W=np.array([L[z]['w'] for z in Zs])
def gam(f,Z):
    Z=np.clip(Z,Zs[0],Zs[-1]); return np.interp(Z,Zs,AL)/8.686*1e3*np.sqrt(f/f0)*1.0+2j*np.pi*f/c*np.sqrt(np.interp(Z,Zs,EE))
D=dict(Ron=5.2,Coff=.025e-12,Roff=5.2,Ls=.05e-9)
def zd(f,on,d=D): w=2j*np.pi*f; return (d['Ron'] if on else d['Roff']+1/(w*d['Coff']))+w*d['Ls']
def tlin(Z0,g,l,ZL): t=np.tanh(g*l*1e-3); return Z0*(ZL+Z0*t)/(Z0+ZL*t)
def load(f,on,x,d=D):
    """x: Za, la (line before the diode), Zb, lb (open stub behind it); mm"""
    Za,la,Zb,lb=x; zs=Zb/np.tanh(gam(f,Zb)*lb*1e-3); return tlin(Za,gam(f,Za),la,zd(f,on,d)+zs)
def Y2(Z0,th):   # line as 2-port Y (g*l)
    return np.array([[1/np.tanh(th),-1/np.sinh(th)],[-1/np.sinh(th),1/np.tanh(th)]])/Z0
def blc(f,lh,lv):
    """4-port S: 1 in, 2 through, 3 coupled, 4 isolated. series arms 35.36 (1-2, 4-3), shunt arms 50 (1-4, 2-3)"""
    n=len(f); Y=np.zeros((n,4,4),complex)
    for a,b,Z,l in ((0,1,35.36,lh),(3,2,35.36,lh),(0,3,50.,lv),(1,2,50.,lv)):
        y=Y2(Z,gam(f,Z)*l*1e-3); 
        for i,p in enumerate((a,b)):
            for j,q in enumerate((a,b)): Y[:,p,q]+=y[i,j]
    I=np.eye(4); return np.linalg.solve(I+50*Y,I-50*Y)
lq=lambda Z:L[Z]['lg']/4
def bit(f,x,d=D,S=None):
    """two-port S (in = 1, out = 4) for on and off"""
    S=blc(f,lq(35.36),lq(50)) if S is None else S; o=[]
    for on in (1,0):
        z=load(f,on,x,d); G=(z-50)/(z+50); e=[0,3]; i=[1,2]
        A=S[:,e][:,:,e]; B=S[:,e][:,:,i]; C=S[:,i][:,:,e]; Q=S[:,i][:,:,i]; g=G[:,None,None]*np.eye(2)
        o.append(A+B@g@np.linalg.solve(np.eye(2)-Q@g,C))
    return o
db=lambda x:20*np.log10(np.abs(x)); ph=lambda x:np.degrees(np.angle(x))
F=np.array([25.7,25.85,26.0,26.15,26.3])*1e9
def dph(x,S,t,d):
    a,b=bit(F,x,d,S); p=ph(a[2,1,0]/b[2,1,0]); return abs((abs(p)-t+180)%360-180)
def design(t):
    S=blc(F,lq(35.36),lq(50))
    def cost(x):
        a,b=bit(F,x,S=S); p=ph(a[:,1,0]/b[:,1,0]*np.exp(-1j*np.radians(t))); q=ph(a[:,1,0]/b[:,1,0]*np.exp(1j*np.radians(t))); p=p if abs(p).mean()<abs(q).mean() else q
        la,lb=db(a[:,1,0]),db(b[:,1,0]); return np.abs(p).max()/1.5-1.5*(la.mean()+lb.mean())/2+2.*np.abs(la-lb).max()+.1*max(0,18+max(db(a[:,0,0]).max(),db(b[:,0,0]).max()))+sum(abs(dph(x,S,t,dict(D,Coff=c_,Ron=r_,Roff=r_)))*.35 for c_,r_ in ((.022e-12,4.5),(.030e-12,7.)))
    r=differential_evolution(cost,[(36,86),(.25,3.0),(36,86),(.25,3.3)],seed=2,maxiter=160,popsize=14,tol=1e-6); return r.x
if __name__=='__main__':
    R={}; f=np.linspace(24,28,81)*1e9; k=40
    for t in (45,90,180):
        x=design(t); a,b=bit(f,x); R[t]=dict(x=list(x),w=[float(np.interp(z,Zs,W)) for z in (x[0],x[2])],dphi=float(ph(a[k,1,0]/b[k,1,0])),on=float(db(a[k,1,0])),off=float(db(b[k,1,0])),rl=float(max(db(a[k,0,0]),db(b[k,0,0])))); print(t,R[t])
    # cascade of three bits with 2 x 0.6 mm lines between, eight states
    def cas(f,code,d=D):
        Tt=None
        for t,bb in zip((180,90,45),code):
            s=bit(f,R[t]['x'],d)[0 if bb else 1]; T=np.empty_like(s); T[:,0,0]=1/s[:,1,0]; T[:,0,1]=-s[:,1,1]/s[:,1,0]; T[:,1,0]=s[:,0,0]/s[:,1,0]; T[:,1,1]=s[:,0,1]-s[:,0,0]*s[:,1,1]/s[:,1,0]
            g=np.exp(gam(f,50.)*1.2e-3); P=np.zeros_like(T); P[:,0,0]=g; P[:,1,1]=1/g; T=T@P; Tt=T if Tt is None else Tt@T
        return np.array([Tt[:,1,0]/Tt[:,0,0],1/Tt[:,0,0]])
    C=[(i>>2&1,i>>1&1,i&1) for i in range(8)]; ALL=np.array([cas(f,q) for q in C]); p=ALL[:,1]; R['states']=dict(db=[float(x) for x in db(p[:,k])],ph=[float(ph(x/p[0,k])%360) for x in p[:,k]],rl=[float(x) for x in db(ALL[:,0,k])])
    R['sign']=[float(np.sign(R[t]['dphi'])) for t in (180,90,45)]
    # error against the ideal, over frequency
    best=[]
    for i in range(len(f)):
        z=p[:,i]/p[0,i]; a=np.unwrap(np.sort(ph(z)%360)*np.pi/180)*180/np.pi; e=a-np.arange(8)*45; e-=e.mean(); best.append([float(e.std()),float(db(p[:,i]).mean()),float(db(p[:,i]).std())])
    R['f']=list(f/1e9); R['err']=best; print(R['states']); print('rms phase, mean loss, rms amp at 25.5,26,26.5',best[30],best[40],best[50])
    np.savez('shifter.npz',f=f,p=p,rl=ALL[:,0]); json.dump(R,open('shifter.json','w'))
    for nm,dd in (('Ron 7, C .030',dict(D,Ron=7.,Roff=7.,Coff=.030e-12)),('L .03',dict(D,Ls=.03e-9)),('L .1',dict(D,Ls=.1e-9))):
        q=np.array([cas(f[k:k+1],s,dd)[1,0] for s in C]); a=np.sort(ph(q/q[0])%360); e=np.unwrap(a*np.pi/180)*180/np.pi-np.arange(8)*45; print(nm,'loss',db(q).mean().round(2),'rms ph',(e-e.mean()).std().round(1),'rms amp',db(q).std().round(2))
