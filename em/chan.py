"""One complete channel in 3D: shorted bias-return stub, 180, 90 and 45 degree bits in one lid pocket. Ports: in, out, six diode gaps."""
import sys,json,pickle,itertools,numpy as np
from shapely.geometry import box; from shapely.ops import unary_union; from shapely.affinity import translate
from pbit import *; from lines import line
O=('180','90','45'); L=line(.203,3.55,.0027); ws=float(np.interp(90,sorted(L),[L[z]['w'] for z in sorted(L)])); lq=float(np.interp(90,sorted(L),[L[z]['lg'] for z in sorted(L)]))/4
def geo3(gap=.45,ys=-3.3,yi=-4.6,lk=1.):
    B=[geo(json.load(open(f'pb_{t}.json')),Lf=.5) for t in O]; off=[0.]; 
    for a,b in zip(B,B[1:]): off.append(off[-1]+max(p.bounds[3] for p in a[0][1:])+gap-min(p.bounds[1] for p in b[0][1:]))
    y1=off[-1]+max(p.bounds[3] for p in B[-1][0][1:])+.45; xe=w5/2+lq*lk; main=[box(-w5/2,yi,w5/2,y1),box(0,ys-ws/2,xe,ys+ws/2)]; oth=[]; D_=[]
    for (P,pt,bb),o in zip(B,off): main.append(translate(P[0],0,o)); oth+=[translate(p,0,o) for p in P[1:]]; D_+=[dict(q,y=q['y']+o) for q in pt[2:]]
    return [unary_union(main)]+oth,[dict(k='v',x=0,y=yi,w=w5),dict(k='v',x=0,y=y1,w=w5)]+D_,(X0,yi-.6,X1,y1+.6),[(xe,ys,ws)],off
def states(o,d=D):
    f=o['f']; S=o['S']; R={}
    for st in itertools.product((0,1),repeat=3):      # st = (180, 90, 45); 1 = diodes conduct
        G=np.stack([(zd(f,st[i//2],d)-50)/(zd(f,st[i//2],d)+50) for i in range(6)],1); T=[]
        for k in range(len(f)): g=np.diag(G[k]); A=S[k]; T.append(A[:2,:2]+A[:2,2:]@g@np.linalg.solve(np.eye(6)-A[2:,2:]@g,A[2:,:2]))
        R[st]=np.array(T)
    return R
def rep3(o,d=D):
    R=states(o,d); r0=R[0,0,0][:,1,0]; out=[]
    for st in sorted(R): T=R[st]; want=-(st[0]*180+st[1]*90+st[2]*45); ph=dg(T[:,1,0]/r0); e=(ph-want+180)%360-180; out.append((want,e,db(T[:,1,0]),db(T[:,0,0]),db(T[:,1,1])))
    return sorted(out,key=lambda q:-q[0])
if __name__=='__main__':
    e,r=float(sys.argv[1]),float(sys.argv[2]); nf=int(sys.argv[3]) if len(sys.argv)>3 else 5; P,pt,bb,sh,off=geo3(); print(np.round(bb,2),'stub',round(ws,3),round(lq,2),np.round(off,2),flush=True)
    o=iso(run,P,pt,bb,(25.5,26.5,nf),e,r,shorts=sh,name='chan'); o['off']=off; pickle.dump(o,open('chan.pkl','wb')); print('tets',o['tets'],round(o['t']))
    for w,e,a,i,u in rep3(o): print(w,'err',np.round(e,1),'S21',np.round(a,2),'in',np.round(i,1),'out',np.round(u,1))
