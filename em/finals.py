"""final runs: divider, channel, pin; each with a field map. python3 finals.py <div|chan|pin|col> <edge> <res> <nf>"""
import sys,json,pickle,numpy as np; from iso import iso
def fmap(d,f,ports,amps,z,st=.06e-3):
    fd=d.field.find(freq=f); E=0
    for p,a in zip(ports,amps): fd.excite_port(p); c=fd.cutplane(st,z=z*1e-3); E=E+a*np.nan_to_num(np.asarray(c.Ez))
    return dict(x=np.asarray(c.x)*1e3,y=np.asarray(c.y)*1e3,E=E)
def div(e,r,nf):
    import divider as D; o,s,d=D.solve(edge=e,res=r,f=(25.5,26.5,nf)); o['M']=fmap(d,26e9,[1],[1.],-.1,.08e-3); return o
def divodd(e,r,nf):
    import divider as D; return D.solve(edge=e,res=r,f=(25.5,26.5,nf),odd=True)[0]
def chan(e,r,nf):
    import chan as C; P,pt,bb,sh,off=C.geo3(); o,m,d=C.run(P,pt,bb,(25.5,26.5,nf),e,r,shorts=sh,name='chan',keep=True); o['off']=off; k=int(abs(o['f']-26e9).argmin()); o['M']={}
    for st in ((0,0,0),(1,1,1)):
        G=np.diag([(C.zd(o['f'],st[i//2])[k]-50)/(C.zd(o['f'],st[i//2])[k]+50) for i in range(6)]); A=o['S'][k]; b=np.linalg.solve(np.eye(6)-A[2:,2:]@G,A[2:,0]); a=G@b
        o['M'][st]=fmap(d,26e9,[1]+list(range(3,9)),[1.,*a],-.1)
    return o
def pinr(e,r,nf):
    import pin as P; v=json.load(open('colpin_best.json')); return P.run([v[0],v[1],.25,v[2],v[3]],f=(25,27,nf),edge=e,res=r)
def colr(e,r,nf):
    import colpin as C; v=json.load(open('colpin_best.json')); p=dict(C.P7); [p.__setitem__(a,p[a]*v[5]) for a in ('Lp','Lc','Ll')]; return C.colpin(p,[v[0],v[1],.25,v[2],v[3],v[4]],f=(25,27,nf),edge=e,res=r)
if __name__=='__main__':
    k,e,r,nf=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]); o=iso({'div':div,'divodd':divodd,'chan':chan,'pin':pinr,'col':colr}[k],e,r,nf); pickle.dump(o,open(f'fin_{k}.pkl','wb')); print(k,e,r,'tets',o.get('tets'),'t',round(o['t']),flush=True); S=o['S']; db=lambda x:20*np.log10(abs(x))
    if k=='div':
        import divider as D; D.show(o)
    if k=='chan':
        import chan as C
        for w,er,a,i,u in C.rep3(o): print(w,'err',np.round(er,1),'S21',np.round(a,2),'in',np.round(i,1),'out',np.round(u,1))
    if k=='pin': print('S11',np.round(db(S[0,0]),1),'S22',np.round(db(S[1,1]),1),'S21',np.round(db(S[1,0]),2),'lost',np.round(-10*np.log10(abs(S[0,0])**2+abs(S[1,0])**2),2))
    if k=='col': print(np.round(o['f']/1e9,2),np.round(db(S),1))
