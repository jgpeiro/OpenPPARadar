import sys; sys.path.insert(0,'.'); from lib import *
import json; from matplotlib import colormaps
Y=json.load(open('../calc/system.json')); PL=json.load(open('../sim/pll.json')); m=lambda v:str(v).replace('-','−')
# ---- stack-up with feed pin
s=S(700,262,'Array board stack-up'); x,w=170,290; y=24
Ly=[('L1 antenna copper','cu',9),('RO4003C, 0.508 mm','sub',62),('L2 ground','cu',6),('Bond ply, 0.10 mm','fr',18),('L3 control lines','cu',6),('FR-4 core, 0.10 mm','fr',18),('L4 +3.3 V and −1.7 V','cu',6),('Bond ply, 0.10 mm','fr',18),('L5 ground','cu',6),('RO4003C, 0.203 mm','sub',26),('L6 RF circuits and parts','cu',9)]
Y0=y; pos={}
for n,k,h in Ly: s.rect(x,y,w,h,T[k],'#8d8d8d' if k!='cu' else '#b06a35',.8); s.text(x-8,y+h/2+4,n,10.6,INK if k=='cu' else SUB,'end',w=600 if k=='cu' else 400); pos[n]=(y,h); y+=h
xc=x+120; 
for n in ('L2 ground','L3 control lines','L4 +3.3 V and −1.7 V','L5 ground'): a,h=pos[n]; s.rect(xc-26,a-.5,52,h+1,T['fr'],'none',0)
a,h=pos['L2 ground']; s.rect(xc-26,a-.5,52,h+1,T['sub'],'none',0)
s.rect(xc-4,Y0,8,y-Y0,'#d08a50','#8a4f24',1)
for q in (-84,84): s.rect(xc+q-4,Y0,8,y-Y0,'#c9c9c9','#777',1)
s.rect(x,Y0-3,40,15,'#f7f9f6','none',0) if 0 else None
s.rect(xc+20,y,36,12,'#444','#222',1); s.text(xc+64,y+11,'diode',10.2,SUB,'start')
L=[(Y0+30,xc+4,'Feed pin, 0.30 mm hole','one through via from L6 to the patch'),(pos['L3 control lines'][0]+16,xc+84,'Ground vias through the whole board','in rows between the columns'),(y-14,xc+120,'RF side: divider, shifters, diodes','one lid pocket per channel')]
for yy,xx,t,u in L: s.line((xx,yy),(488,yy),st=LINE,sw=.8); s.circ(xx,yy,1.8,INK,INK); s.text(494,yy,t,10.8,INK,'start',w=600); s.text(494,yy+13,u,10.2,SUB,'start')
s.text(x+w/2,y+34,'Total about 1.2 mm. Heights are not to scale.',10.2,SUB); s.save('p07_stack')
# ---- waveform
s=S(700,232,'Sweep timing'); x0,x1=66,660; yb,yt=118,34; T_=64; k=(x1-x0)/(3*T_)
s.line((x0,yb),(x1+14,yb),st=LINE); s.text(x0-10,yb+4,'f₀ − 75 MHz',10.2,SUB,'end') if 0 else None
s.text(60,yt+4,'+75 MHz',10.2,SUB,'end'); s.text(60,yb+4,'−75 MHz',10.2,SUB,'end'); s.text(60,(yt+yb)/2+4,'26 GHz',10.2,SUB,'end')
for i in range(3):
    a=x0+i*T_*k; s.rect(a+6.4*k,yt-8,51.2*k,yb-yt+8,'#f3f7fd','none',0); s.line((a,yb),(a+59*k,yt-6),(a+64*k,yb),st=RF,sw=2.2); s.line((a+5*k,yb),(a+(59+5*(1-5/59))*k if 0 else a+63.6*k,yt+1),st=IF,sw=1.6,dash='5 3')
s.text(x0+32*k,yt-14,'1024 samples, 51.2 µs',10.6,INK); s.dim(x0,yb+14,x0+64*k,yb+14,'64 µs',tp=(x0+32*k,yb+28)); s.text(x0+100*k,yb+28,'blue: transmitted, green: echo, delayed',10.6,SUB,'start') if 0 else s.text(x0+80*k,yb+28,'blue: transmitted; green: echo, delayed',10.6,SUB,'start')
yb2=176; 
for i in range(21): s.rect(x0+i*(x1-x0)/21,yb2,(x1-x0)/21-2,18,T[RF] if i else RF,RF,.9)
s.text(60,yb2+13,'21 beams',10.2,SUB,'end'); s.text(x0,yb2+34,'One beam: 128 sweeps, 8.2 ms',10.6,INK,'start'); s.text(x1,yb2+34,'One scan from −45° to +45°: 0.18 s',10.6,INK,'end'); s.save('p09_wave')
# ---- pll
z=np.load('../sim/pll.npz'); s=S(700,250,'Oscillator'); c=Chart(s,52,40,276,158,(1e3,1e7),(-140,-60),[1e3,1e4,1e5,1e6,1e7],[-140,-120,-100,-80,-60],'Offset from the carrier','Phase noise at 26 GHz (dBc/Hz)',log=True,fx=lambda v:{1e3:'1 kHz',1e4:'10 kHz',1e5:'100 kHz',1e6:'1 MHz',1e7:'10 MHz'}[v],fy=m)
c.plot(z['o'],z['vco'],LINE,1.5,'5 3'); c.plot(z['o'],z['inb'],LO,1.5); c.plot(z['o'],z['tot'],RF,2.4); c.lab(1.3e4,-68,'free oscillator',0,0,w=400); c.lab(1.6e4,-111,'synthesiser part',-10,0,w=400) if 0 else c.lab(1.2e3,-104,'synthesiser part',0,0,w=400); c.lab(1.6e6,-104,'total',6,0)
c=Chart(s,410,40,270,158,(0,64),(-.4,.4),[0,16,32,48,64],[-.4,-.2,0,.2,.4],'Time within one sweep (µs)','Frequency error of the sweep (MHz)',fy=m); c.band(6.4,57.6,'#f3f7fd'); c.plot(z['t'],z['e']/1e6,RF); s.text(c.X(32),52,'samples taken here',10.4,SUB); s.save('p10_pll')
