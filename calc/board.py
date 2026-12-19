"""Whole array board: 3D divider + 16 x 3D channel (by state) + coupled columns, solved together with all reflections"""
import sys,json,pickle,numpy as np; sys.path.insert(0,'../em'); sys.path.insert(0,'.')
import arr; from arr import A,el,feat,n,k,d,N
H=json.load(open('../em/channel.json')); f=np.array(H['f']); ST=np.array(H['re'])+1j*np.array(H['im'])      # state, f, 2, 2 ; state i = -45 i degrees
e=pickle.load(open('../em/fin_div.pkl','rb'))['S']; o=pickle.load(open('../em/fin_divodd.pkl','rb'))['S']; E=pickle.load(open('../em/embed.pkl','rb'))
def full(i):
    ev,od=e[i][1:9,1:9],o[i][:8,:8]; s,c=(ev+od)/2,(ev-od)/2; J=np.arange(8)[::-1]; S=np.zeros((16,16),complex); S[8:,8:]=s; S[:8,:8]=s[np.ix_(J,J)]; S[8:,:8]=c[:,J]; S[:8,8:]=c[J,:]; v=e[i][1:9,0]/np.sqrt(2); return S,np.r_[v[J],v],e[i][0,0]
fe=np.asarray(E['f']); SE=np.asarray(E['S']); print('embed',SE.shape,fe/1e9)
def ant(fr):
    c=SE[:,0,0].copy(); c[1:]/=np.sqrt(2); G=np.zeros((16,16),complex)      # self, next, second neighbour (one frequency, half model)
    for a in range(16):
        for b in range(16):
            if abs(a-b)<len(c): G[a,b]=c[abs(a-b)]
    return G
def board(st,i,refl=True):
    S,v,s11=full(i); T=ST[st,i]; G=ant(f[i]) if refl else np.zeros((16,16)); I=np.eye(16); D=lambda q:np.diag(T[:,q[0],q[1]]); 
    if not refl: return T[:,1,0]*v
    X=np.linalg.solve(I-D((1,1))@G,D((1,0)))            # x = X a1
    B=D((0,0))+D((0,1))@G@X; a1=np.linalg.solve(I-S@B,v); return X@a1
w=arr.w*np.sign(1); beams=np.unique(np.round(np.degrees(np.arcsin(np.linspace(-np.sin(np.radians(45)),np.sin(np.radians(45)),21))),0)).astype(int)
def states(t,off,cal=None):
    p=-k*d*n*np.sin(np.radians(t))+off; want=np.mod(-p,2*np.pi)          # state s gives -45 s degrees
    if cal is None: return np.round(want/(np.pi/4)).astype(int)%8
    c=np.exp(1j*p); return np.array([np.argmax(np.real(cal[:,j]/abs(cal[:,j])*np.conj(c[j]))) for j in range(16)])
if __name__=='__main__':
    R={}; mid=len(f)//2; O=np.arange(16)/16*np.pi/4; S,v,s11=full(mid); ph=np.degrees(np.angle(v/v[8])); am=20*np.log10(abs(v)/(w/np.linalg.norm(w)))
    R['div']=dict(loss=float(-10*np.log10((abs(v)**2).sum())),amp=[float(q) for q in am],ph=[float(q) for q in ph],s11=float(20*np.log10(abs(s11)))); print('divider loss',R['div']['loss'],'phase',np.round(ph,1))
    cal=ST[:,mid,1,0][:,None]*v[None,:]; pat=lambda a:np.abs(A@a)**2*el
    for nm,c in (('nominal',None),('calibrated',cal)):
        one=[];two=[];pt=[];ls=[];gl=[];pick={}
        for t in beams:
            q=[]
            for of in O: st=states(t,of,c); a=board(st,mid); q.append((a,pat(a)))
            z=min(((feat(q[i][1]*q[j][1])[2],i,j) for i in range(16) for j in range(i,16)),key=lambda u:u[0]); two.append(z[0]); pick[int(t)]=z[1:]
            for i in z[1:]: a,P=q[i]; F=feat(P); one.append(F[2]); pt.append(F[0]-t); ls.append(-10*np.log10((abs(a)**2).sum())); ideal=abs(A@(w/np.linalg.norm(w)*np.exp(-1j*k*d*n*np.sin(np.radians(t)))))**2*el; gl.append(10*np.log10(ideal.max())-F[3])
        R[nm]=dict(two_worst=float(max(two)),two_med=float(np.median(two)),one_worst=float(max(one)),point=float(np.std(pt)),pmax=float(np.max(np.abs(pt))),loss=float(np.mean(ls)),gloss=float(np.mean(gl)),gl0=float(np.mean(gl[20:22])),glmax=float(max(gl))); print(nm,{k_:round(v_,2) for k_,v_ in R[nm].items()})
        R[nm]['pick']=pick
        if c is not None:
            S0={}
            for t in (0,21,45):
                tt=int(beams[abs(beams-t).argmin()]); i,j=pick[tt]; S0[f'a{t}']=pat(board(states(tt,O[i],c),mid)); S0[f'b{t}']=pat(board(states(tt,O[j],c),mid)); S0[f't{t}']=tt
            np.savez('board.npz',th=np.degrees(arr.th),**S0)
            g=[]
            for m_ in range(len(f)): a=board(states(0,O[pick[0][0]],c),m_); g.append(10*np.log10(pat(a).max()))
            R['band']=[float(x-g[mid]) for x in g]; print('gain over band',np.round(R['band'],2))
    json.dump(R,open('board.json','w'))
