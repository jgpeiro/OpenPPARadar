from bit import *
X=json.load(open('../calc/shifter.json'))['90']; print(X); v=[1.718,1.762,X['w'][0],X['x'][1],X['w'][1],X['x'][3]]; o=run(v,edge=.14,f=(26,26.1,1),keep=True); o,m,d=o; S=o['S'][0]; print(np.round(db(S),1)); print(np.round(dg(S))); 
print([ (p.area,len(p.interiors),p.bounds) for p in o['P']])
fd=d.field.find(freq=26e9); fd.excite_port(1); c=fd.cutplane(.05*mm,z=-.1*mm); import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; plt.pcolormesh(c.x*1e3,c.y*1e3,np.abs(c.Ez)); plt.axis('equal'); plt.savefig('/tmp/b.png',dpi=70)
from shifter import blc,F; print(np.round(db(blc(np.array([26e9]),1.718,1.762)[0]),1))
