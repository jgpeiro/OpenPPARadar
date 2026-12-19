from colfin import *
v=np.array(json.load(open('col_best.json')))
import sys
k=float(sys.argv[1]); w=v*np.array([k,k,k,k,1]); print(np.round(w,3))
o,m,d,a=go(w,float(sys.argv[2]),.32,f=(25,27,5)); shw(o); e=[elev(o,d,x) for x in (25.75,26.,26.25)]; print([(round(q['eff'],2),round(q['pk'],1),round(q['sll'],1),round(q['bw'],1)) for q in e],o['Y'],o['yc'][-1]); json.dump(list(map(float,w)),open('col_try.json','w'))
