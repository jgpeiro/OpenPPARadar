"""Weighting made in pairs: the last split level is an equal Wilkinson, the levels above set the taper"""
import numpy as np,json,arr
from arr import *
w0=arr.w; pw=np.repeat([np.sqrt((w0[2*i]**2+w0[2*i+1]**2)/2) for i in range(8)],2); pw/=np.sqrt((pw**2).sum()); eta=pw.sum()**2/16
print('pairs',np.round(pw[8::2]/pw[8],3),'eta dB',10*np.log10(eta)); P=lambda t,o: pat(t,3,w=pw,off=o); O=np.arange(16)/16*np.pi/4; beams=range(-45,46,1); tw=[]
for t in beams:
    q=[P(t,o) for o in O]; tw.append(min(feat(q[i]*q[j])[2] for i in range(16) for j in range(i,16)))
print('ideal phase SLL',feat(pat(0,w=pw))[2],'two-way worst',max(tw),'median',np.median(tw))
p=pw[8::2]**2; a=p[0]+p[1]; b=p[2]+p[3]; R=dict(p=list(p/p.sum()),top=[a/(a+b),b/(a+b)],inner=[p[0]/a,p[1]/a],outer=[p[2]/b,p[3]/b],eta=10*np.log10(eta),sll2=max(tw),sll0=feat(pat(0,w=pw))[2]); print(R); json.dump(R,open('taper.json','w'),default=float)
