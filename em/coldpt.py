"""does the via at the RF-cold end of the bias line matter? extra ports there, closed with open, 50 ohm, short"""
import json,numpy as np,sys; from pbit import *; from iso import iso
def job(t):
    v=json.load(open(f'pb_{t}.json')); P,pt,bb=geo(v); lh,lv,wa,la,wb,lb,lc,ls=v; xe=lh+w5/2+la+GAP+lb; xc=xe-.10
    for y,s in ((0,-1),(lv,1)): e=y+s*(wb/2+lc); pt=pt+[dict(k='v',x=xc-.17,y=e+s*.3,w=.2)]
    return run(P,pt,bb,edge=.22,res=.42)
if __name__=='__main__':
  for t in ('180','90','45'):
      o=iso(job,t); S=o['S']; 
      for nm,G in (('open',1.),('169 ohm',(169-50)/219),('50 ohm',0.),('short',-1.)):
          a,b,c,d_=S[:,:4,:4],S[:,:4,4:],S[:,4:,:4],S[:,4:,4:]; g=np.eye(2)*G; T=a+b@g@np.linalg.solve(np.eye(2)-d_@g,c); r=rep(dict(o,S=T)); print(t,nm,{k:np.round(x,1).tolist() for k,x in r.items()},flush=True)
