"""One control line of the array board in ngspice: driver, 100 pF, two 169 ohm resistors, longest printed line, two PIN diodes"""
import subprocess,numpy as np,json
def run(ro,cl,tag,on=3.3,off=-1.7):
    c=f"""one bit
.model pin D(IS=1.77e-13 N=2 RS=5.2 CJO=0.03p VJ=1.2 M=0.2 TT=4n BV=45)
Vd d 0 PULSE({off} {on} 20n 2n 2n 100n 250n)
Ro d a {ro}
C1 a 0 100p
"""+''.join(f"R{i} a b{i} 169\nT{i} b{i} 0 c{i} 0 Z0=45 TD={cl*6.6e-3}n\nCx{i} c{i} 0 1.5p\nD{i} c{i} 0 pin\n" for i in (1,2))+f""".control
tran 0.05n 240n 0 0.05n
wrdata {tag}.dat v(a) v(c1) i(Vd) v(b1)
.endc
.end
"""
    open(tag+'.cir','w').write(c); subprocess.run(['ngspice','-b',tag+'.cir'],capture_output=True); d=np.loadtxt(tag+'.dat'); return d[:,0]*1e9,d[:,1],d[:,3],d[:,5],(d[:,1]-d[:,7])/169
R={}
for n,ro,cl in (('typ',12,19.),('slow',35,30.)):
    t,va,vd,iv,idd=run(ro,cl,'sw_'+n); I0=idd[(t>110)&(t<118)].mean(); on=t[(t>20)&(idd>=.9*I0)][0]-21; off=t[(t>123)&(vd<0)][0]-123; back=t[(t>123)&(vd<-1.5)][0]-123
    R[n]=dict(I=I0*1e3,V=float(vd[(t>110)&(t<118)].mean()),on=float(on),off=float(off),back=float(back),ipk=float(np.abs(iv).max()*1e3)); print(n,R[n])
    if n=='slow': np.savez('switch.npz',t=t,va=va,vd=vd,i=idd)
json.dump(R,open('switch.json','w'))
