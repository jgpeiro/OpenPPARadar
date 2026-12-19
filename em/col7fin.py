from col7 import *
v=json.load(open('col7_best.json')); out={}
for e,r,n in ((.25,.33,9),(.125,.34,7)):
    o,m,d,a=col(mk(v,7,[3.4]*4),(24.75,27,10) if n==9 else (25,27.0,9),edge=e,res=r,keep=True); s=20*np.log10(abs(o['S'])); fs=(25.5,25.75,26,26.25)
    E=[elev(o,d,f) for f in fs]; print(e,round(o['t']),' '.join('%.2f:%.1f'%(a/1e9,b) for a,b in zip(o['f'],s)),[(q['eff'].__round__(2),round(q['pk'],1),round(q['sll'],1),round(q['bw'],1)) for q in E],flush=True)
    out[e]=dict(f=o['f'],S=o['S'],E=E,yc=o['yc'],Y=o['Y'],p=o['p'])
fd=d.field.find(freq=25.83e9); fd.excite_port(1); cp=fd.cutplane(.08*mm,z=-.25*mm); out['map']=dict(x=cp.x,y=cp.y,Ez=cp.Ez); cs=fd.cutplane(.08*mm,x=.02*mm); out['side']=dict(y=cs.y,z=cs.z,Ey=cs.Ey,Ez=cs.Ez)
pickle.dump(out,open('col7.pkl','wb'))
