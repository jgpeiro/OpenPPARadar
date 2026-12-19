import sys; sys.path.insert(0,'.'); from lib import *
import json,pickle; from matplotlib import colormaps
B=pickle.load(open('../em/bit.pkl','rb')); SH=json.load(open('../calc/shifter.json')); SZ=np.load('../calc/shifter.npz'); o=B['o']; m=lambda v:str(v).replace('-','−')
# ---- principle: one bit and the chain
s=S(700,262,'Phase shifter')
s.text(12,14,'One bit',11.5,INK,'start',w=600); x,y=60,70; w,h=92,84
for a in (y,y+h): s.tl(x,a-7,w,14)
for a in (x,x+w): s.tl(a-5,y+7,10,h-14)
s.line((20,y+h),(x-5,y+h)); s.line((20,y),(x-5,y)); s.arrow((20,y+h),(46,y+h)); s.arrow((46,y),(20,y)); s.text(26,y+h+16,'in',11); s.text(26,y-9,'out',11); s.text(x+w/2,y+h/2+4,'quarter-wave\nhybrid',10.6,SUB)
for a,q in ((y,-1),(y+h,1)):
    s.tl(x+w+5,a-3.5,46,7); s.line((x+w+51,a),(x+w+66,a)); s.diode(x+w+74,a,'l',schottky=False); s.line((x+w+81,a),(x+w+94,a)); s.tl(x+w+94,a-9,34,18); s.ind(x+w+111,a+9,24,'v') if q<0 else s.ind(x+w+111,a-33,24,'v')
s.line((x+w+111,y+33),(x+w+111,y+h-33)); s.dot(x+w+111,y+h/2); s.line((x+w+111,y+h/2),(x+w+138,y+h/2)); s.res(x+w+138,y+h/2,26); s.line((x+w+164,y+h/2),(x+w+178,y+h/2),st=DC); s.text(x+w+184,y+h/2-4,'beam bit',10.6,INK,'start'); s.text(x+w+184,y+h/2+10,'+3.3 V or −1.7 V',10.2,SUB,'start')
s.text(x+w+74,y-16,'PIN diode',10.6); s.text(x+w+128,y+h+30,'open stub',10.6)
s.text(12,y+h+52,'The wave splits, bounces off both stubs and leaves at the other port.',10.6,SUB,'start'); s.text(12,y+h+67,'A conducting diode adds the stub to the line and changes the phase of the bounce.',10.6,SUB,'start')
s.text(480,14,'One channel',11.5,INK,'start',w=600)
X=528
for i,(t,c) in enumerate((('To the antenna column',RF),('45° bit',RF),('90° bit',RF),('180° bit',RF),('From the 1:16 divider',RF))):
    yy=30+i*42
    if i in(0,4): s.text(X+8 if 0 else X,yy+14,t,10.8)
    else: s.box(X-48,yy,96,26,t,RF)
    if i<4: s.arrow((X,yy+42+(0 if i<3 else 2)),(X,yy+(26 if i else 20)),st=RF)
s.line((X+48,127),(X+84,127)); s.line((X+84,127),(X+84,136)); s.gnd(X+84,136); s.text(X+96,118,'quarter-wave\nline: common\nground for all\ndiode currents',10.2,SUB,'start') if 0 else s.text(X+66,160,'one shorted quarter-\nwave line is the DC\nreturn for all diodes',10.2,SUB,'start')
s.save('p05_shifter')
# ---- field of the bit, results
s=S(700,444,'Phase shifter bit, 3D result'); x,y=np.asarray(B['x'])*1e3,np.asarray(B['y'])*1e3; t=abs(x[0,0]-x[1,0])>1e-9; P=o['P']; bb=o['bb']; k=31.
for j,(nm,tt,dd) in enumerate((('on','Diodes conducting','0.97 dB loss'),('off','Diodes off','0.55 dB loss'))):
    E=B['M'][nm]; E=E.T if t else E; V=np.real(E*np.exp(-1j*.9)); mx=np.percentile(abs(np.real(B['M']['on'])),99.5); img=(colormaps['RdBu_r'](np.clip(V/mx/2+.5,0,1))[...,:3]*255).astype(np.uint8)[::-1]
    x0=24+j*200; W_=(bb[2]-bb[0])*k*1.0; H_=(bb[3]-bb[1])*k; s.img(img,x0,38,W_,H_); s.text(x0,16,tt,11.5,INK,'start',w=600); s.text(x0,30,dd,10.6,SUB,'start')
    for p in P:
        for r in [p.exterior]+list(p.interiors): s.line(*[(x0+(a-bb[0])*k,38+(bb[3]-b)*k) for a,b in list(r.coords)[:-1]],close=True,st=INK,sw=.9)
    for yy in (0,B['v'][1]):
        a=B['v'][0]+.207+B['v'][3]; s.rect(x0+(a-bb[0])*k,38+(bb[3]-yy-.12)*k,.25*k,.24*k,'#fff' if nm=='off' else INK,INK,1)
    s.text(x0+10,38+H_-6,'in',10.6,INK,'start'); s.text(x0+10,50,'out',10.6,INK,'start')
f=o['f']/1e9; c=Chart(s,478,56,200,150,(24.5,27.5),(80,100),[25,26,27],[80,85,90,95,100],'Frequency (GHz)','Phase step of the 90° bit (°)',fy=m); c.band(25.75,26.25,'#f3f7fd'); c.plot(f,abs(B['r']['dphi']),RF); c.plot(f,abs(B['w']['dphi']),LO,1.6,'5 3'); c.lab(26.9,96,'typical',-48,-2); c.lab(26.0,83.9,'limit diode',-70,16)
y0=38+(bb[3]-bb[1])*k+50
p=SZ['p'][:,40]; z=p/p[0]; R=72; cx,cy=118,y0+88
for r in (1,.75,.5): s.circ(cx,cy,R*r,'none',GRID,1)
s.line((cx-R-6,cy),(cx+R+6,cy),st=GRID); s.line((cx,cy-R-6),(cx,cy+R+6),st=GRID); s.text(20,y0-6,'All eight states at 26 GHz, as seen on a phase dial',11,INK,'start',w=600) if 0 else s.text(20,y0-6,'The eight states at 26 GHz',11.5,INK,'start',w=600)
for v in p:
    a=np.angle(v/p[0]); r=abs(v)*R; s.line((cx,cy),(cx+r*np.cos(a),cy-r*np.sin(a)),st='#9cc3f3',sw=1.3); s.circ(cx+r*np.cos(a),cy-r*np.sin(a),4,RF,'#fff',1.2)
s.text(cx,cy+R+16,'outer ring: no loss',10.2,SUB)
f2=SZ['f']/1e9; e=np.array(SH['err']); c=Chart(s,268,y0+26,172,130,(24,28),(0,8),[24,25,26,27,28],[0,2,4,6,8],'Frequency (GHz)','Phase error, 3 bits (° rms)'); c.band(25.75,26.25,'#f3f7fd'); c.plot(f2,e[:,0],RF)
c=Chart(s,500,y0+26,178,130,(24,28),(-5,0),[24,25,26,27,28],[-5,-4,-3,-2,-1,0],'Frequency (GHz)','Transmission, 3 bits (dB)',fy=m); c.band(25.75,26.25,'#f3f7fd')
for v in SZ['p']: c.plot(f2,20*np.log10(abs(v)),'#9cc3f3',1.2)
c.plot(f2,e[:,1],RF,2.2)
s.h=y0+206; s.save('p06_bit'); print(s.h)
