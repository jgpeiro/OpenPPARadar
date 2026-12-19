"""field-strength maps and near field"""
import sys; sys.path.insert(0,'.'); sys.path.insert(0,'../em'); sys.path.insert(0,'../calc'); from lib import *
import json,pickle,cv2; from matplotlib import colormaps; from shapely import contains_xy; from a7 import grid,rings,m,fx,db
cm=colormaps['inferno']; R0=30
def strength(E,ok=None,ref=None):
    a=20*np.log10(np.abs(E)/ref+1e-9); im=(cm(np.clip(a/R0+1,0,1))[...,:3]*255).astype(np.uint8)
    if ok is not None: im[~ok]=(236,238,240)
    return im
def bar(s,x,y,w=200): s.img((cm(np.linspace(0,1,120))[None,:,:3]*255).astype(np.uint8),x,y,w,9); s.text(x,y+22,f'−{R0} dB',10.4,SUB,'start'); s.text(x+w,y+22,'0 dB, strongest',10.4,SUB,'end')
O=pickle.load(open('../em/fin_chan.pkl','rb')); DV=pickle.load(open('../em/fin_div.pkl','rb')); SP=pickle.load(open('../em/core_spl_fin.pkl','rb')); CH=json.load(open('../em/channel.json'))
W_='#ffffff'
# one channel, two states
s=S(700,10,'Field strength in one channel'); bb=O['bb']; k=660/(bb[3]-bb[1]); H=(bb[2]-bb[0])*k; X=lambda y:20+(y-bb[1])*k; ref=max(np.percentile(abs(O['M'][q]['E']),99.7) for q in O['M'])
for j,(st,t,u) in enumerate((((0,0,0),'All diodes off',f'loss {CH["loss"][0][2]:.1f} dB'),((1,1,1),'All diodes conducting',f'loss {CH["loss"][7][2]:.1f} dB'))):
    y0=24+j*(H+30); _,_,E=grid(O['M'][st]); s.text(20,y0-8,t,11.5,INK,'start',w=600); s.text(20+(90 if j==0 else 138),y0-8,u+' at 26 GHz',10.6,SUB,'start'); s.img(strength(E,ref=ref),20,y0,660,H)
    for r in rings(O['P']): s.line(*[(X(b),y0+(a-bb[0])*k) for a,b in list(r.coords)[:-1]],close=True,st=W_,sw=.7)
    for q in O['ports'][2:]: s.rect(X(q['y'])-.125*k,y0+(q['x']-bb[0]-.125)*k,.25*k,.25*k,'#7fd1ff',W_,.8)
    if j==0: [s.text(X(o+1),y0+H-7,t_+' bit',10.6,W_,w=600) for t_,o in zip(('180°','90°','45°'),O['off'])]; s.text(X(bb[1]+.3),y0+14,'in',10.6,W_,'start'); s.text(X(bb[3]-.3),y0+14,'out',10.6,W_,'end')
s.h=24+2*(H+30)+20; bar(s,20,s.h-38); s.save('p24_str_chan')
# divider
x_,y_,E=grid(DV['M']); xx,yy=np.meshgrid(x_,y_,indexing='ij'); ok=contains_xy(DV['ext'],xx.ravel(),yy.ravel()).reshape(xx.shape); k=660/x_.max(); Hh=(y_.max()-y_.min())*k; s=S(700,Hh+80,'Field strength in the divider'); s.text(20,16,'Right half of the divider; the left half is its mirror image',11.5,INK,'start',w=600)
s.img(strength(E,ok,np.percentile(abs(E[ok]),99.7)).transpose(1,0,2)[::-1],20,26,660,Hh); Yc=lambda b:26+(y_.max()-b)*k
for r in rings(DV['P']): s.line(*[(20+a*k,Yc(b)) for a,b in list(r.coords)[:-1]],close=True,st=W_,sw=.6)
for a,b in DV['R']: s.rect(20+(a-.3)*k,Yc(b)-.15*k,.6*k,.3*k,'#7fd1ff',W_,.5)
[s.text(20+(3+6*q)*k+(0 if q else 0),38,str(9+q),10.4,W_,w=600) for q in range(8)]; s.text(58,Yc(.9),'from the connector',10.4,INK,'start'); bar(s,20,Hh+40); s.save('p25_str_div')
# splitter of the core board
x_,y_,E=grid(SP['M']); b=SP['ext'].bounds; i=(x_>=b[0])&(x_<=b[2]); j=(y_>=b[1])&(y_<=b[3]); x_,y_,E=x_[i],y_[j],E[i][:,j]; xx,yy=np.meshgrid(x_,y_,indexing='ij'); ok=contains_xy(SP['ext'],xx.ravel(),yy.ravel()).reshape(xx.shape); k=660/(b[2]-b[0]); H=(b[3]-b[1])*k; X=lambda a:20+(a-b[0])*k; Yc=lambda q:14+(b[3]-q)*k
s=S(700,H+66,'Field strength in the oscillator splitter'); s.img(strength(E,ok,np.percentile(abs(E[ok]),99.7)).transpose(1,0,2)[::-1],X(x_[0]),Yc(y_[-1]),(x_[-1]-x_[0])*k,(y_[-1]-y_[0])*k)
for r in rings(SP['P']): s.line(*[(X(a),Yc(q)) for a,q in list(r.coords)[:-1]],close=True,st=W_,sw=.8)
for r in rings(SP['G']): s.line(*[(X(a),Yc(q)) for a,q in list(r.coords)[:-1]],close=True,st=W_,sw=.8)
s.text(X(44.8),Yc(-59.5),'from the oscillator',10.8,INK,'end'); s.text(X(26.5),Yc(-63.4),'to the power amplifier',10.8,INK,'start'); s.text(X(33.5),Yc(-57.2),'to the mixer driver',10.8,INK,'start'); bar(s,20,H+26); s.save('p26_str_spl')
# near field in front of the array
Z=np.load('../calc/near_map.npz'); N=json.load(open('../calc/near.json')); s=S(700,640,'Power density in front of the array'); L=1.
for q,(key,t) in enumerate((('s0','Beam straight ahead'),('s45','Beam at 45°'))):
    x0=44+q*336; w=300; h=w*1.2; y0=34; D=Z[key]; im=(cm(np.clip(np.log10(D/.1)/3,0,1))[...,:3]*255).astype(np.uint8)[::-1]; s.text(x0,16,t,11.5,INK,'start',w=600); s.img(im,x0,y0,w,h); P=lambda a,b:(x0+(a+500)/1000*w,y0+h-b/1200*h)
    for lim,col in ((10.,'#7fd1ff'),):
        cs,_=cv2.findContours((cv2.resize(D,None,fx=2,fy=2,interpolation=cv2.INTER_LINEAR)>lim).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
        for c in cs:
            if len(c)>60: s.line(*[P(-500+a*2,4+b*2) for a,b in c[:,0][::4]],close=True,st=col,sw=2,join='round')
    s.rect(*P(-48,10),96*w/1000,3,'#fff','#fff',0)
    for v in (0,400,800,1200): s.text(x0-5,P(0,v)[1]+4,f'{v/1000:g}',10.4,SUB,'end')
    for v in (-500,0,500): s.text(P(v,0)[0],y0+h+15,m(f'{v/1000:g}'),10.4,SUB)
    s.text(x0+w/2,y0+h+31,'Sideways (m)',11,SUB)
s.text(14,y0+h/2,'Distance from the array (m)',11,SUB,rot=-90); y1=y0+h+58
s.img((cm(np.linspace(0,1,120))[None,:,:3]*255).astype(np.uint8),44,y1,220,9); [s.text(44+220*i/3,y1+23,t,10.4,SUB) for i,t in enumerate(('0.1','1','10','100 W/m²'))]; s.line((44,y1+46),(70,y1+46),st='#3aa0dd',sw=2.4); s.text(78,y1+50,'10 W/m², the limit used for the public',10.6,INK,'start')
a=np.load('../calc/near_0.npz'); c=Chart(s,424,y1+14,256,110,(20,2000),(.1,100),[20,50,100,200,500,1000,2000],[],'Distance (mm)','Strongest power density, beam straight ahead (W/m²)',log=True,fx=fx,fy=m) if 0 else None
zz=a['z']/1e3; c=Chart(s,424,y1+14,256,110,(.02,2),(-1,2),[.05,.2,.5,2],[-1,0,1,2],'Distance (m)','Strongest value, straight ahead (W/m²)',log=True,fx=fx,fy=lambda v:f'{10**v:g}'); k=zz<=2; c.plot(zz[k],np.log10(a['far'][k]),LINE,1.6,dash='5 3'); c.plot(zz[k],np.log10(a['s'][k]),RF,2.2); c.lab(.6,1.25,'simple formula',0,0,w=400); c.lab(.024,.5,'sum of all patches',0,0,w=400); c.limit([(.02,1),(2,1)])
s.h=y1+172; s.save('p27_near')
