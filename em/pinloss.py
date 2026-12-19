import json,numpy as np,colpin as C; from iso import iso; from finals import *
def job(tm,tr,e=.22,r=.33):
    v=json.load(open('colpin_best.json')); p=dict(C.P7); [p.__setitem__(a,p[a]*v[5]) for a in ('Lp','Lc','Ll')]
    o,m,d,air=C.colpin(p,[v[0],v[1],.25,v[2],v[3],v[4]],f=(25.5,26.5,3),edge=e,res=r,keep=True,tm=tm,tr=tr); P=[]
    for f in o['f']:
        fd=d.field.find(freq=float(f)); fd.excite_port(1); c=fd.cutplane(.15e-3,z=3e-3); a=lambda q:np.nan_to_num(np.asarray(q)); x,y=np.asarray(c.x),np.asarray(c.y); dA=abs((x.max()-x.min())/(x.shape[0]-1 if x[0,0]!=x[1,0] else x.shape[1]-1)*(y.max()-y.min())/(y.shape[1]-1 if x[0,0]!=x[1,0] else y.shape[0]-1)); P.append(float(.5*np.real(a(c.Ex)*np.conj(a(c.Hy))-a(c.Ey)*np.conj(a(c.Hx))).sum()*dA))
    S=o['S']; return np.array(P)/(1-abs(S)**2),20*np.log10(abs(S))
if __name__=='__main__':
    R={t:iso(job,*t) for t in ((.018,.0027),(0,.0027),(0,0))}
    for t in R: print(t,R[t][0],np.round(R[t][1],1))
    a,b,c=[R[t][0] for t in R]; print('FR-4 loss dB',-10*np.log10(a/b),'RO loss',-10*np.log10(b/c))
