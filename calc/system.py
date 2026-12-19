import numpy as np, json
lin=lambda x:10**(x/10); dB=lambda x:10*np.log10(x); c=299792458.; f0=26e9; lam=c/f0; R={}
G=json.load(open('../em/gain.json')); SH=json.load(open('shifter.json')); A=json.load(open('array.json'))
BD=json.load(open('board.json')); CH=json.load(open('../em/channel.json')); i0=len(CH['f'])//2; lc=float(np.mean(np.array(CH['loss'])[:,i0])); ld=BD['div']['loss']; lr=BD['calibrated']['gloss']-lc-ld
los=[('RF connector and launch',.4),('Cable to the core board',.3),('Lines on the core board',.3),('1:16 divider',ld),('One channel: three bits with bias parts',lc),('Allowance for rough copper and two short jogs',1.0),('Reflections between the parts, phase rounding',lr),('Feed pin through the board',.25)]
Lb=sum(x[1] for x in los); R['los']=los; R['Lb']=Lb; Ga=G['Garr']; Ppa=27.; EIRP=Ppa-Lb+Ga; R.update(Ga=Ga,Ppa=Ppa,EIRP=EIRP,EIRPw=lin(EIRP)/1e3,Prad=Ppa-Lb)
R['safe']=float(np.sqrt(lin(EIRP)/1e3/(4*np.pi*10)))
# receiver noise behind the array board
st=[('LNA, ADL8142',29.,1.8),('I/Q mixer, HMC524A',-9.,9.),('IF amplifier and filter',30.,10.)]; F=1;g=1
for n,gg,nf in st: F+=(lin(nf)-1)/g; g*=lin(gg)
NFr=dB(F); NFs=NFr+Lb-.2; R.update(NFr=NFr,NFs=NFs)      # rounding loss is a gain loss, not a noise source
# waveform modes
fs=20e6; Ns=1024; Ta=Ns/fs; Tc=64e-6; Nc=128; M=[]
for nm,B in (('Long',75e6),('Standard',150e6),('Fine',400e6)):
    S=B/Ta; fb=8.5e6; M.append(dict(name=nm,B=B/1e6,dR=c/2/B,Rmax=fb*c/2/S,slope=S/1e12))
R['modes']=M; R['wave']=dict(fs=fs,Ns=Ns,Ta=Ta,Tc=Tc,Nc=Nc,cpi=Nc*Tc,dv=lam/2/(Nc*Tc),vmax=lam/4/Tc,beams=21,scan=21*(Nc*Tc+.2e-3),rate=fs*2*16*Ta/Tc/1e6)
# radar equation
ISO=50.      # planning value; the model of both arrays with the absorber strip gives about 60 dB, without housing and window
Lproc=1.3+1.3+.7; Lscan=1.0; Limp=1.5; _z=np.load('../sim/pll.npz'); _pn=lambda f:float(np.interp(np.log10(f),np.log10(_z['o']),_z['tot'])); _lk=lambda f,iso=None:Ppa-2*Lb-(iso if iso is not None else ISO)+_pn(f)+20*np.log10(2*np.sin(np.pi*f*2e-9)); Lleak=10*np.log10(1+lin(_lk(8e6)+174-NFr)); R['Lleak']=float(Lleak); R['leakex']={str(f):[float(_lk(f)-(-174+NFr)),float(10*np.log10(1+lin(_lk(f)+174-NFr)))] for f in (3e5,1e6,3e6,8e6)}; R['leakex55']=float(10*np.log10(1+lin(_lk(1e6,55.)+174-NFr))); R['Lsum']=Lproc+Lscan+Limp+Lleak
def snr(sig,r,Ti=Nc*Ta,rain=0.,P=Ppa,ga=Ga): return P-Lb+ga+ga-Lb+sig+20*np.log10(lam)-30*np.log10(4*np.pi)-40*np.log10(r)-30-(dB(1.380649e-23*290)+(NFr))+dB(Ti)-R['Lsum']-2*(rain+.15)*r/1000
r=np.logspace(1,3.5,400); T=[('Car',10),('Person',0),('Small drone',-20)]; det=21.
def rng(sig,**k): s=snr(sig,r,**k); return float(np.interp(-det,-s,r))
R['det']=det; R['range']={n:dict(s=s,r=rng(s),r13=float(np.interp(-13.2,-snr(s,r),r)),rain=rng(s,rain=1.6),lic=rng(s,P=20-Ga+Lb),snr100=float(snr(s,100.))) for n,s in T}
R['noise']=dict(Pn=float(dB(1.380649e-23*290)+30+NFr-dB(Nc*Ta)))
# scan to 45 deg: two-way loss
R['scan45']=2*(1.3+.1); 
# leakage
iso=ISO; lk=Ppa-2*Lb-iso+0; R['leak']=dict(iso=iso,lna=lk,mix=lk+29,op1=9.)    # isolation between the two antennas
tau=2e-9; pn1=-102.7; res=pn1+20*np.log10(2*np.sin(np.pi*1e6*tau)); R['leakpn']=dict(tau=tau,res=res,floor=lk+res,therm=-174+NFr)
# PLL
N=40.625; R['pll']=dict(N=N,inband=-224+20*np.log10(N)+76+20*np.log10(16),pfd=40)
print(json.dumps(R,indent=0,default=float)); json.dump(R,open('system.json','w'),default=float); np.savez('range.npz',r=r,**{n:snr(s,r) for n,s in T})
