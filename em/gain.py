import pickle,numpy as np,json
o=pickle.load(open('embed.pkl','rb')); ap=o['ap']; f=o['f'][0]; k=2*np.pi*f/299792458.; eta=376.73
n=np.nan_to_num; x,y=np.asarray(ap['x']),np.asarray(ap['y']); tr=abs(x[0,0]-x[1,0])<1e-12
q={m:n(np.asarray(ap[m])) for m in ('Ex','Ey','Hx','Hy')}
if tr: x,y=x.T,y.T; q={m:v.T for m,v in q.items()}
xs,ys=x[:,0],y[0]; dx,dy=xs[1]-xs[0],ys[1]-ys[0]; wt=np.ones(len(xs)); wt[0]=wt[-1]=.5
Sz=.5*np.real(q['Ex']*q['Hy'].conj()-q['Ey']*q['Hx'].conj()); Pr=2*(Sz*wt[:,None]).sum()*dx*dy       # both halves
# tangential E only, ground-plane image: E_ff ~ j k/(2 pi) * ...; symmetric: Ey even, Ex odd in x
def far(th,ph):
    u,v=np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph); Fy=2*((np.cos(k*xs*u)*wt)@q['Ey']@np.exp(1j*k*ys*v))*dx*dy; Fx=2j*((np.sin(k*xs*u)*wt)@q['Ex']@np.exp(1j*k*ys*v))*dx*dy
    Et=Fx*np.cos(ph)+Fy*np.sin(ph); Ep=np.cos(th)*(-Fx*np.sin(ph)+Fy*np.cos(ph)); return k**2/(4*np.pi**2)*(abs(Et)**2+abs(Ep)**2)/(2*eta)   # W/sr
T=np.radians(np.arange(0,90,2)+1); Ph=np.radians(np.arange(0,360,4)); U=np.array([[far(t,p) for p in Ph] for t in T]); Pf=(U*np.sin(T)[:,None]).sum()*np.radians(2)*np.radians(4)
Pin=2*1.0   # each half is driven with 1 W
az=np.arange(-90,91); g=np.array([far(np.radians(abs(a)),0 if a>=0 else np.pi) for a in az])*4*np.pi/Pin
S=o['S'][:,:,0]; s=S[:,0].copy(); s[1:]/=np.sqrt(2); 
print('Poynting',Pr,'far field',Pf,'of',Pin*(1-abs(S[0,0])**2),'; coupling',np.round(20*np.log10(abs(s)),1)); D=far(0,0)*4*np.pi/Pf; print('column directivity %.1f dBi, realised gain %.1f dBi, efficiency incl. coupling %.2f dB'%(10*np.log10(D),10*np.log10(g[90]),10*np.log10(Pf/Pin)))
th=np.arange(0,61,5); d=6e-3; G=[s[0]+2*sum(s[m]*np.cos(m*2*np.pi*26e9/299792458.*d*np.sin(np.radians(t))) for m in (1,2)) for t in th]
ge=10*np.log10(g/g[90]); fit=np.polyfit(np.log10(np.cos(np.radians(az[(abs(az)<=60)&(az!=0)]))),ge[(abs(az)<=60)&(az!=0)]/10,1)[0]
print('element pattern at 15..60',np.round(ge[90+np.array([15,30,45,60])],1),'cos exponent',round(fit,2)); print('active match',np.round(20*np.log10(abs(np.array(G))),1))
eta_t=10**(-.0432); N=16; print('array gain broadside',10*np.log10(N*eta_t*g[90]))
json.dump(dict(cpl=[float(v) for v in 20*np.log10(abs(s))],D=float(10*np.log10(D)),g=float(10*np.log10(g[90])),rad=float(10*np.log10(Pf/Pin)),radp=float(10*np.log10(Pr/Pin)),az=az.tolist(),ge=ge.tolist(),exp=float(fit),act=[[float(a),float(20*np.log10(abs(b)))] for a,b in zip(th,G)],Garr=float(10*np.log10(N*eta_t*g[90]))),open('gain.json','w'))
