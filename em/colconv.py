from colfin import *
for e,r in ((.10,.16),(.07,.2)): o,m,d,a=go(v,e,r,f=(25.5,27.5,5)); shw(o); z=50*(1+o['S'])/(1-o['S']); print(np.round(z,1),m.mesh.n_tets)
