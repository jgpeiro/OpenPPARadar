"""FMCW loop: ADF4159 at VCO/16, 100 MHz comparison, HMC739. Linear model: phase noise and ramp error"""
import numpy as np, json
from scipy.signal import TransferFunction, lsim, StateSpace
N=16.25*16; fpd=100e6; Icp=2.5e-3; R={}
def loop(Kv,fc=300e3,pm=58,K0=400e6):
    wc=2*np.pi*fc; T1=(1/np.cos(np.radians(pm))-np.tan(np.radians(pm)))/wc; T2=1/(wc**2*T1); Ct=Icp*K0/(N*wc**2)*np.sqrt((1+(wc*T2)**2)/(1+(wc*T1)**2))
    # open loop L = Icp*Kv*(1+sT2)/(N s^2 Ct (1+sT1)); closed loop error E=1/(1+L)
    k=Icp*Kv/(N*Ct); return k,T1,T2,Ct
def ramp(Kv,B=150e6,Ta=51.2e-6,Tc=64e-6,Tup=59e-6,**q):
    k,T1,T2,_=loop(Kv,**q); dt=20e-9; t=np.arange(0,4*Tc,dt); x=t%Tc; S=B/Ta; fr=np.where(x<Tup,S*x,S*Tup*(1-(x-Tup)/(Tc-Tup)))    # wanted frequency
    # frequency error: e = E(s) fr ; E = s^2(1+sT1)/(s^2(1+sT1)+k(1+sT2))
    y=lsim(TransferFunction([T1,1,0,0],[T1,1,k*T2,k]),fr,t)[1]; m=(t>=3*Tc); return (t[m]-3*Tc)*1e6,fr[m]/1e6,y[m]
o=np.logspace(3,7.3,400); s=2j*np.pi*o
def pn(Kv,**q):
    k,T1,T2,_=loop(Kv,**q); L=k*(1+s*T2)/(s**2*(1+s*T1)); H=abs(L/(1+L))**2; E=abs(1/(1+L))**2; vco=10**((-93-20*np.log10(o/1e5))/10)*(1+(1e4/o)); inb=10**(-95.7/10)*(1+3e3/o); return 10*np.log10(vco*E+inb*H),10*np.log10(vco),10*np.log10(inb*H)
tot,v,i=pn(400e6); R['pn']={x:float(np.interp(np.log10(float(x)),np.log10(o),tot)) for x in ('1e4','1e5','1e6')}
for Kv in (200e6,400e6,800e6):
    t,f,e=ramp(Kv); w=(t>=6.4)&(t<=57.6); R[f'k{int(Kv/1e6)}']=dict(max=float(abs(e[w]).max()),rms=float(e[w].std()),end=float(abs(e[(t>12)&(t<57.6)]).max())); L=loop(Kv); print(Kv,R[f'k{int(Kv/1e6)}'],'peak noise',max(pn(Kv)[0]).round(1))
    if Kv==400e6: np.savez('pll.npz',o=o,tot=tot,v=v,i=i,t=t,f=f,e=e)
print(R['pn']); json.dump(R,open('pll.json','w'))
