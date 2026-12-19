"""IF chain in ngspice: 50 ohm load with RF trap, ADA4898 (x5), two high-pass poles, ADA4940 (x5) with low-pass, LC filter to the ADC"""
import subprocess,numpy as np,json,re
V=dict(C1='1.5n',R1='200',Rg='100',Rf='402',C2='1.5n',R2='200',Rfb='1k',Cfb='12p',Ls='680n',Cs='330p')
def run(V):
    n=f'''* IF chain
Vs s 0 DC 0 AC 1
Rs s a 50
Rt a 0 1k
Cht a h 3.3p
Rht h 0 49.9
L1 a b 82n
Cl b 0 22p
C1 b p {V['C1']}
R1 p 0 {V['R1']}
* ADA4898-2: GBW 65 MHz, 0.9 nV
Eo1 x1 0 p m 1e5
Ro1 x1 y1 1k
Co1 y1 0 {1/(2*np.pi*650*1e3)}
Eb1 o1 0 y1 0 1
Rg m 0 {V['Rg']}
Rf o1 m {V['Rf']}
C2 o1 q {V['C2']}
* differential stage, single-ended in, gain 5
R2 q inm {V['R2']}
Eo2 x2 0 0 inm 5e3
Ro2 x2 y2 1k
Co2 y2 0 {1/(2*np.pi*52e3*1e3)}
Eb2 o2 0 y2 0 1
Rfb o2 inm {V['Rfb']}
Cfb o2 inm {V['Cfb']}
* one half of the differential output filter (out- is the mirror image)
R3 o2 f1 33
L2 f1 f2 {V['Ls']}
C3 f2 0 {V['Cs']}
R4 f2 0 500
.ac dec 60 1k 100meg
.noise v(f2) Vs dec 20 10k 30meg
.control
set wr_vecnames
set wr_singlescale
ac dec 60 1k 100meg
wrdata ifa_ac.txt vm(f2) vp(f2)
noise v(f2) Vs dec 20 10k 30meg
setplot noise1
wrdata ifa_n.txt onoise_spectrum inoise_spectrum
.endc
.end'''
    open('ifa.cir','w').write(n); r=subprocess.run(['ngspice','-b','ifa.cir'],capture_output=True,text=True); a=np.loadtxt('ifa_ac.txt',skiprows=1); return a[:,0],a[:,1]*2*2   # full differential output over the voltage at a matched 50 ohm load
f,g=run(V); d=20*np.log10(g); p=lambda x:float(np.interp(np.log10(x),np.log10(f),d)); pk=d.max(); print('peak %.1f dB'%pk,{k:round(p(k*1e6)-pk,1) for k in (.1,.3,.5,1,2,4,6,8.5,10,12,20,31.5)}); json.dump(dict(V=V,peak=pk,at={str(k):p(k*1e6)-pk for k in (.1,.3,.5,1,2,4,6,8.5,10,12,20,31.5)}),open('ifa.json','w')); np.savez('ifa.npz',f=f,d=d)
