"""Sweep loop with the real parts: ADF4159 (PFD 40 MHz from 80 MHz), HMC739 / 16, active filter with an op amp on 10.5 V"""
import numpy as np,json
from scipy.signal import TransferFunction,lsim
N=26e9/16/40e6*16; Nc=26e9/16/40e6; Kv=400e6; R={'N':Nc}
o=np.logspace(3,7.3,500); s=2j*np.pi*o
# inverting stage: CP -> node with R2+C2 || C1 feedback around the op amp, then R3 C3 to VTUNE
def loop(Icp,R2,C1,C2,R3,C3,Kv,gbw=145e6):
    Zf=lambda s:1/(s*C1+1/(R2+1/(s*C2))); H3=lambda s:1/(1+s*R3*C3); op=lambda s:1/(1+s/(2*np.pi*gbw)); return lambda s:Icp*Kv*Zf(s)*H3(s)*op(s)/(N*s)
E=np.array([1,1.2,1.5,1.8,2.2,2.7,3.3,3.9,4.7,5.6,6.8,8.2]); sn=lambda v:min((e*10.**d for e in E for d in range(-13,5)),key=lambda q:abs(np.log(q/v)))
fc,pm=300e3,np.radians(56); wc=2*np.pi*fc; R3,C3=220.,100e-12; extra=np.arctan(wc*R3*C3); T1=(1/np.cos(pm+extra)-np.tan(pm+extra))/wc; T2=1/(wc**2*T1); Icp=2.5e-3
Ct=Icp*Kv/(N*wc**2)*np.sqrt((1+(wc*T2)**2)/(1+(wc*T1)**2)); C1=Ct*T1/T2; C2=Ct-C1; R2=T2/C2; v=dict(R2=sn(R2),C1=sn(C1),C2=sn(C2),R3=R3,C3=C3); print(v,'exact',R2,C1,C2)
for k in (200e6,400e6,800e6):
    I=min(Icp*Kv/k,4.8e-3) ; L=loop(I,Kv=k,**v)(s); i=np.where(abs(L)<1)[0][0]; p=180+np.degrees(np.unwrap(np.angle(L)))[i]; p=p-360 if p>180 else p; print(k/1e6,'Icp %.2f mA'%(I*1e3),'fc %.0f kHz pm %.0f'%(o[i]/1e3,p)); R[str(int(k/1e6))]=dict(I=I,fc=o[i],pm=p)
L=loop(Icp,Kv=Kv,**v)(s); H=abs(L/(1+L))**2; Er=abs(1/(1+L))**2; inb=-224+20*np.log10(N)+10*np.log10(40e6); vco=10**((-93-20*np.log10(o/1e5))/10)*(1+1e4/o)
# thermal noise of R3 and op amp noise (7 nV) on VTUNE
vn=(4*1.38e-23*290*(R3)+(7e-9)**2); nr=vn*Kv**2/o**2/2*Er; tot=10*np.log10(vco*Er+10**(inb/10)*(1+3e3/o)*H+nr); at={q:float(np.interp(np.log10(q),np.log10(o),tot)) for q in (1e4,1e5,1e6)}; print('inband',inb,at,'resistor and op amp at 1 MHz',10*np.log10(np.interp(1e6,o,nr))); R.update(inband=inb,at=at,vals=v)
# sweep error by direct simulation
def err(k,I):
    num=np.poly1d([v['R2']*v['C2'],1])*I*k; a=np.poly1d([v['C1']*v['C2']*v['R2'],v['C1']+v['C2'],0]); b=np.poly1d([v['R3']*v['C3'],1]); D=np.poly1d([N,0])*a*b
    t=np.arange(0,4*64e-6,2e-8); x=t%64e-6; S=150e6/51.2e-6; f=np.where(x<59e-6,S*x,S*59e-6*(1-(x-59e-6)/5e-6)); y=lsim(TransferFunction(D.coeffs,(D+num).coeffs),f,t)[1]; m=t>=3*64e-6; return (t[m]-3*64e-6)*1e6,y[m]
for k in (200e6,400e6,800e6):
    t,e=err(k,R[str(int(k/1e6))]['I']); w=(t>6.4)&(t<57.6); late=(t>12)&(t<57.6); R[str(int(k/1e6))].update(max=float(abs(e[w]).max()),late=float(abs(e[late]).max())); print(k/1e6,'error in samples %.0f kHz, after 12 us %.1f kHz'%(abs(e[w]).max()/1e3,abs(e[late]).max()/1e3))
t,e=err(4e8,Icp); np.savez('pll.npz',o=o,tot=tot,vco=10*np.log10(vco),inb=inb+10*np.log10((1+3e3/o)*H),t=t,e=e); json.dump(R,open('pll.json','w'),default=float)
