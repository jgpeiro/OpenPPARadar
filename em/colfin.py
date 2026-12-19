from colopt import *
v=json.load(open('col_best.json')); 
def go(v,edge,res,f=(25,27,9),**k): return col(mk(v),f,edge=edge,res=res,keep=True,**k)
def shw(o,d=None): print(round(o['t']),'s',' '.join('%.2f:%.1f'%(a/1e9,20*np.log10(abs(b))) for a,b in zip(o['f'],o['S'])),flush=True)
if __name__=="__main__":
  for e,r in ((.4,.28),(.25,.2),(.16,.16)): o,m,d,a=go(v,e,r); shw(o)
