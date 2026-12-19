import numpy as np,divider as D; from iso import iso; from rundiv import job
import sys
for q,w in ((1.35,1.2),(1.35,1.35),(1.25,1.2),(1.45,1.35)):
    o=iso(job,edge=.35,res=.45,qi=q,wi=w); S=o['S'][:,0,0]; print(q,w,np.round(20*np.log10(abs(S)),1),np.round(np.angle(S,deg=True)),flush=True)
