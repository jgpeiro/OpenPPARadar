from bit import *
v=json.load(open('bit_best.json')); o,m,d=run(v,f=(24.5,27.5,7),edge=.08,keep=True); r=rep(o); print(round(o['t']),{k:np.round(x,2).tolist() for k,x in r.items()})
w=rep(o,dict(D,Ron=7.,Roff=7.,Coff=.03e-12)); print('limit diode',{k:np.round(x,2).tolist() for k,x in w.items()})
fd=d.field.find(freq=26e9); i=int(abs(o['f']-26e9).argmin()); M={}
for nm,on in (('on',1),('off',0)):
    b,a=embed(o,on); E=0
    for p,x in ((1,1.),(3,a[i,0,0]),(4,a[i,1,0])): fd.excite_port(p); c=fd.cutplane(.03*mm,z=-.1*mm); E=E+x*np.nan_to_num(np.asarray(c.Ez))
    M[nm]=E
pickle.dump(dict(o=o,r=r,w=w,x=c.x,y=c.y,M=M,v=v),open('bit.pkl','wb'))
