import sys; sys.path.insert(0,'.'); sys.path.insert(0,'../em'); sys.path.insert(0,'../calc'); from lib import *
import json,pickle; from matplotlib import colormaps; from shapely.affinity import translate,scale
m=lambda v:str(v).replace('-','−'); CH=json.load(open('../em/channel.json')); O=pickle.load(open('../em/fin_chan.pkl','rb')); DV=pickle.load(open('../em/fin_div.pkl','rb'))
def rings(P): return [r for p in P for r in [p.exterior]+list(p.interiors)]
def grid(M):
    x,y,E=M['x'],M['y'],M['E']; 
    if abs(x[0,0]-x[1,0])<1e-9: x,y,E=x.T,y.T,E.T
    return x[:,0],y[0],E             # E[x,y]
# ---- the channel lying on its side: y of the board runs to the right
s=S(700,560,'One channel in 3D'); bb=O['bb']; k=660/(bb[3]-bb[1]); H=(bb[2]-bb[0])*k; X=lambda y:20+(y-bb[1])*k
mx=None
for j,(st,t,u) in enumerate((((0,0,0),'All diodes off',f'loss {CH["loss"][0][2]:.1f} dB'),((1,1,1),'All diodes conducting',f'loss {CH["loss"][7][2]:.1f} dB'))):
    y0=24+j*(H+30); x_,y_,E=grid(O['M'][st]); mx=mx or np.percentile(abs(E),99.0); V=np.real(E*np.exp(-.6j)); img=(colormaps['RdBu_r'](np.clip(V/mx/2+.5,0,1))[...,:3]*255).astype(np.uint8)
    s.text(20,y0-8,t,11.5,INK,'start',w=600); s.text(20+(90 if j==0 else 138),y0-8,u+' at 26 GHz',10.6,SUB,'start'); s.img(img,20,y0,660,H)
    for r in rings(O['P']): s.line(*[(X(b),y0+(a-bb[0])*k) for a,b in list(r.coords)[:-1]],close=True,st=INK,sw=.8)
    for q in O['ports'][2:]: s.rect(X(q['y'])-.125*k,y0+(q['x']-bb[0]-.125)*k,.25*k,.25*k,'#fff' if j==0 else INK,INK,1)
    if j==0:
        for t_,o in zip(('180°','90°','45°'),O['off']): s.text(X(o+1),y0+H-8,t_+' bit',10.6,INK,w=600)
        s.text(X(-4.3),y0+14,'in',10.6,INK,'start'); s.text(X(bb[3]-1.0),y0+14,'out',10.6,INK,'end'); s.text(X(-3.15),y0+H-8,'bias return',10.2,INK,'end' if 0 else 'middle')
y1=24+2*(H+30)+34; f=np.array(CH['f'])/1e9; PE=np.array(CH['phase_err']); L=np.array(CH['loss']); TS=np.array(CH['re'])+1j*np.array(CH['im']); R=66; cx,cy=96,y1+74
s.text(20,y1-12,'The eight states at 26 GHz',11.5,INK,'start',w=600)
for r in (1,.75,.5): s.circ(cx,cy,R*r,'none',GRID,1)
for q in range(8):
    z=TS[q,2,1,0]/TS[0,2,1,0]*abs(TS[0,2,1,0]); s.line((cx,cy),(cx+R*z.real,cy-R*z.imag),st='#9cc3f3',sw=1.3); s.circ(cx+R*z.real,cy-R*z.imag,4,RF,'#fff',1.2)
s.text(cx,cy+R+16,'outer ring: no loss',10.2,SUB); fx=lambda v:f'{v:g}'
c=Chart(s,250,y1+10,180,130,(25.5,26.5),(-12,12),[25.5,26,26.5],[-12,-6,0,6,12],'Frequency (GHz)','Phase error of the eight states (°)',fx=fx,fy=m); c.band(25.75,26.25,'#f3f7fd'); [c.plot(f,PE[q],RF,1.3) for q in range(8)]
c=Chart(s,496,y1+10,180,130,(25.5,26.5),(-4,0),[25.5,26,26.5],[-4,-3,-2,-1,0],'Frequency (GHz)','Transmission (dB)',fx=fx,fy=m); c.band(25.75,26.25,'#f3f7fd'); [c.plot(f,-L[q],'#9cc3f3',1.3) for q in range(8)]; c.plot(f,-L.mean(0),RF,2.4)
s.h=y1+190; s.save('p06_chan')
# ---- divider
B=json.load(open('../calc/board.json')); s=S(700,470,'1:16 divider in 3D'); x_,y_,E=grid(DV['M']); from shapely import contains_xy
xx,yy=np.meshgrid(x_,y_,indexing='ij'); ok=contains_xy(DV['ext'],xx.ravel(),yy.ravel()).reshape(xx.shape); k=660/(x_.max()*1.0-0); y0=26; Hh=(y_.max()-y_.min())*k; mx=np.percentile(abs(E[ok]),98.5); V=np.real(E*np.exp(-.4j)); img=(colormaps['RdBu_r'](np.clip(V/mx/2+.5,0,1))[...,:3]*255).astype(np.uint8); img[~ok]=(236,238,240); s.img(img.transpose(1,0,2)[::-1],20,y0,660,Hh); s.text(20,16,'Right half, with the field at one instant. The left half is its mirror image',11.5,INK,'start',w=600)
Yc=lambda b:y0+(y_.max()-b)*k
for r in rings(DV['P']): s.line(*[(20+a*k,Yc(b)) for a,b in list(r.coords)[:-1]],close=True,st=INK,sw=.8)
for a,b in DV['R']: s.rect(20+(a-.3)*k,Yc(b)-.15*k,.6*k,.3*k,INK,INK,.5)
s.text(40,Yc(1.4),'from the connector',10.4,INK,'start'); s.text(20+24*k+20,Yc(5.6),'unequal junction',10.4,INK,'start'); s.text(20+42*k+18,Yc(13.4),'equal divider with resistor',10.4,INK,'middle') if 0 else None
for q in range(8): s.text(20+(3+6*q)*k,y0-0+12,str(9+q),10.4,INK,w=600)
y1=y0+Hh+42; w=np.load('../calc/array.npz')['w']; w=w/np.linalg.norm(w); want=20*np.log10(w[8:]/w.max()); got=want+np.array(B['div']['amp'])[8:]; got=got+B['div']['loss']
c=Chart(s,52,y1,180,132,(8.5,16.5),(-14,2),[9,11,13,15],[-12,-8,-4,0],'Column','Power at the outputs (dB)',fx=str,fy=m)
for q in range(8): s.circ(c.X(9+q),c.Y(want[q]),6.5,'none',INK,1.2); s.circ(c.X(9+q),c.Y(got[q]),3.4,RF,RF,1)
s.circ(c.X(9.2),c.Y(-10.2),6.5,'none',INK,1.2); s.text(c.X(9.2)+12,c.Y(-10.2)+4,'wanted',10.4,INK,'start'); s.circ(c.X(9.2),c.Y(-12.4),3.4,RF,RF); s.text(c.X(9.2)+12,c.Y(-12.4)+4,'3D model',10.4,INK,'start')
c=Chart(s,284,y1,160,132,(8.5,16.5),(-6,6),[9,11,13,15],[-6,-3,0,3,6],'Column','Phase difference (°)',fx=str,fy=m); ph=np.array(B['div']['ph'])[8:]
for fi,col in ((0,'#9cc3f3'),(4,'#9cc3f3'),(2,RF)):
    b=DV['S'][fi][1:9,0]; p=np.angle(b/b[0],deg=True); p=p-p.mean(); c.plot(range(9,17),p,col,1.4 if fi!=2 else 2.2)
c.lab(9,5,'26 GHz ± 0.5 GHz',6,0,w=400)
f=DV['f']/1e9; c=Chart(s,512,y1,166,132,(25.5,26.5),(-40,0),[25.5,26,26.5],[-40,-30,-20,-10,0],'Frequency (GHz)','Reflection at the connector (dB)',fx=fx,fy=m); c.band(25.75,26.25,'#f3f7fd'); c.plot(f,20*np.log10(abs(DV['S'][:,0,0])),RF); s.h=y1+180; s.save('p15_div')
# ---- column with the pin: two meshes
s=S(700,236,'Column fed by the real pin'); c=Chart(s,52,34,290,150,(25,27),(-40,0),[25,25.5,26,26.5,27],[-40,-30,-20,-10,0],'Frequency (GHz)','Reflection, all columns in step (dB)',fx=fx,fy=m); c.band(25.75,26.25,'#f3f7fd')
for fn,col,d in (('../em/col_c.pkl','#9cc3f3',None),('../em/fin_col.pkl',RF,None)): o=pickle.load(open(fn,'rb')); c.plot(o['f']/1e9,20*np.log10(abs(o['S'])),col,2.2)
c.lab(26.36,-9.5,'0.25 mm mesh',-2,-14,w=400) if 0 else None; s.line((262,166),(280,166),st='#9cc3f3',sw=2.2) if 0 else None
s.line((390,52),(412,52),st='#9cc3f3',sw=2.4); s.text(420,56,'mesh 0.25 mm at the copper edges',10.8,INK,'start'); s.line((390,74),(412,74),st=RF,sw=2.4); s.text(420,78,'mesh 0.16 mm',10.8,INK,'start'); s.text(390,106,'A finer mesh moves the curve up in frequency.\nThe steps seen so far put the true centre close to\n26.0 GHz. The band below −10 dB is about 1.5 GHz wide.',10.8,SUB,'start',ls=1.4); s.save('p16_pin')
# ---- board patterns
z=np.load('../calc/board.npz'); s=S(700,262,'Beams of the whole array board'); pk=z['a0'].max(); D=z['th']; c=Chart(s,44,40,292,166,(-90,90),(-40,2),[-90,-45,0,45,90],[-40,-30,-20,-10,0],'Azimuth angle (°)','One array (dB)',fx=m,fy=m); s.text(44,14,'Straight ahead, 20° and 45°' if 0 else 'Three beams',11.5,INK,'start',w=600)
for t,col in (('21','#9cc3f3'),('45',LO),('0',RF)): c.plot(D[::4],10*np.log10(z['a'+t]/pk+1e-9)[::4],col,2)
c=Chart(s,398,40,292,166,(-90,90),(-60,2),[-90,-45,0,45,90],[-60,-40,-20,0],'Azimuth angle (°)','Transmit and receive together (dB)',fx=m,fy=m)
for t,col in (('21','#9cc3f3'),('45',LO),('0',RF)): q=z['a'+t]*z['b'+t]; c.plot(D[::4],10*np.log10(q/(z['a0']*z['b0']).max()+1e-9)[::4],col,2)
c.limit([(-90,-30),(90,-30)]); s.save('p17_board'); print({t:int(z['t'+t]) for t in ('0','21','45')})
# ---- IF chain
z=np.load('../sim/ifa.npz'); s=S(700,236,'Receiver filter'); print(z['f'][[0,-1]],z['d'][[0,-1]],z['d'].max()); g=z['d']; g=g-g.max(); u=1e6 if z['f'].max()>1e5 else 1
c=Chart(s,52,34,400,150,(.1,40),(-50,5),[.1,.3,1,3,10,30],[-50,-40,-30,-20,-10,0],'Frequency of the beat note (MHz)','Gain relative to the maximum (dB)',log=True,fx=fx,fy=m); c.band(.1,8.5,'#f3f7fd','wanted echoes'); c.plot(z['f']/u,g,IF,2.2)
s.text(480,60,'Maximum gain 37 dB.\nBelow 1 MHz the gain falls, because\nnear echoes are strong. At 8.5 MHz,\nthe farthest range, it is 0.8 dB lower.\nAt 31.5 MHz, where noise would fold\nback into the band, it is 36 dB lower.',10.8,SUB,'start',ls=1.45); s.save('p18_if')
# ---- floor plan with the true copper
s=S(700,478,'RF side of the array board'); k=5.25; X0,Y0=24,20; s.rect(X0,Y0,124*k,80*k,'#f6f4ea',INK,1.2,3); P=lambda a,b:(X0+a*k,Y0+b*k); cx=62; yp=27.; xs=[cx+(i-7.5)*6 for i in range(16)]
s.rect(*P(11,yp-2.4),102*k,48.6*k,'#fff','#b9b9b9',1,3,dash='5 3')
for i in range(18):
    for j in range(7): s.rect(*P(cx+(i-8.5)*6-1.7,yp-1.08-1.6+(j-3)*6.72),3.4*k,2.8*k,'none','#e2d9c4',.7,dash='2 2')
hc=O['ports'][1]['y']; yin=O['ports'][0]['y']; yc0=yp+3.0+hc        # board y of channel y=0
for i,xx in enumerate(xs):
    if i: s.line(P(xx-3,yp-2.4),P(xx-3,yp+3+hc-yin),st='#cfd4da',sw=2.4)
    for p in O['P']: s.line(*[P(xx-2+a,yc0-b) for a,b in list(p.exterior.coords)[:-1]],close=True,st=RF,sw=.4,fill='#9cc3f3')
    s.line(P(xx-2,yp+3.0),P(xx-2,yp+2.4),P(xx,yp+2.4),P(xx,yp),st='#6aa6ec',sw=2.1); s.circ(*P(xx,yp),3,T['cu'],'#b06a35',1.2)
    for q in O['ports'][2:]: s.rect(*P(xx-2+q['x']-.25,yc0-q['y']-.15),.5*k,.3*k,INK,INK,.3)
yt=yp+3+hc-yin+1.2; ytop=DV['yt']
for sg in (1,-1):
    for p in DV['P']: 
        for r in [p.exterior]: s.line(*[P(cx+sg*a,yt+ytop-b) for a,b in list(r.coords)[:-1]],close=True,st=RF,sw=.4,fill='#9cc3f3')
        for r in p.interiors: s.line(*[P(cx+sg*a,yt+ytop-b) for a,b in list(r.coords)[:-1]],close=True,st=RF,sw=.4,fill='#fff')
for xx in xs: s.line(P(xx,yt),P(xx,yt-.6),P(xx-2,yt-.6),P(xx-2,yt-1.2),st='#6aa6ec',sw=2.1)
ye=yt+ytop; s.rect(*P(59.5,ye),5*k,(80-ye)*k,'#ddd',INK,1.2,1); s.text(P(66,78.6)[0],P(66,78.6)[1],'RF connector, 2.92 mm',10.6,INK,'start')
s.rect(*P(14,4),70*k,15*k,T[DC],DC,1.2,2); s.text(*P(49,10.5),'beam registers and drivers, 6 pairs',11,INK,w=600); s.text(*P(49,13.6),'on the same side, outside the lid',10.2,SUB); s.rect(*P(88,4),22*k,15*k,T[CT],CT,1.2,2); s.text(*P(99,10.5),'control input,',10.6); s.text(*P(99,13.2),'−1.7 V supply',10.6)
s.rect(*P(13,ye-3.4),28*k,6.2*k,'#fff','none',0) if 0 else None; s.text(*P(12.5,ye-1.2),'1:16 divider',11,INK,'start',w=600); s.text(*P(12.5,yp-3.4),'feed pins',10.6,INK,'start'); s.dim(*P(119,yp),*P(119,ye),'%.0f mm'%(ye-yp),tp=P(121.6,(yp+ye)/2),rot=90)
s.text(X0+62*k,Y0+80*k+16,'Blue: copper as simulated. Black: diodes. Grey: lid walls between the channels. Dashed: lid outline and antenna patches behind.',10.4,SUB); s.save('p08_floor'); print('pin to connector',ye-yp,'board',ye)
