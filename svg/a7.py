import sys; sys.path.insert(0,'.'); sys.path.insert(0,'../em'); from lib import *
import json,pickle; from matplotlib import colormaps; from shapely import contains_xy
which=sys.argv[1:]; m=lambda v:str(v).replace('-','−'); fx=lambda v:f'{v:g}'; db=lambda v:20*np.log10(np.abs(v)+1e-12)
def rings(P): return [r for p in P for r in [p.exterior]+list(p.interiors)]
def grid(M):
    x,y,E=M['x'],M['y'],M['E']
    if abs(x[0,0]-x[1,0])<1e-9: x,y,E=x.T,y.T,E.T
    return x[:,0],y[0],E
if 'core' in which:
    o=pickle.load(open('../em/core_spl_fin.pkl','rb')); b1=pickle.load(open('../em/core_spl_fine.pkl','rb')); s=S(700,560,'Oscillator splitter of the core board'); x_,y_,E=grid(o['M']); _b=o['ext'].bounds; i_=(x_>=_b[0])&(x_<=_b[2]); j_=(y_>=_b[1])&(y_<=_b[3]); x_,y_,E=x_[i_],y_[j_],E[i_][:,j_]; xx,yy=np.meshgrid(x_,y_,indexing='ij'); ok=contains_xy(o['ext'],xx.ravel(),yy.ravel()).reshape(xx.shape)
    bb=o['ext'].bounds; k=640/(bb[2]-bb[0]); H=(bb[3]-bb[1])*k; X=lambda a:30+(a-bb[0])*k; Yc=lambda b:26+(bb[3]-b)*k; mx=np.percentile(abs(E[ok]),98.5); V=np.real(E*np.exp(-.9j)); img=(colormaps['RdBu_r'](np.clip(V/mx/2+.5,0,1))[...,:3]*255).astype(np.uint8); img[~ok]=(236,238,240)
    s.text(30,16,'Field under the copper at one instant, 26 GHz',11.5,INK,'start',w=600); s.img(img.transpose(1,0,2)[::-1],X(x_[0]),Yc(y_[-1]),(x_[-1]-x_[0])*k,(y_[-1]-y_[0])*k)
    for r in rings(o['P']): s.line(*[(X(a),Yc(b)) for a,b in list(r.coords)[:-1]],close=True,st=INK,sw=1)
    for r in rings(o['G']): s.line(*[(X(a),Yc(b)) for a,b in list(r.coords)[:-1]],close=True,st=LINE,sw=1,fill='#ddd')
    s.rect(X(39.66-.15),Yc(-62+.095),.3*k,.19*k,INK,INK,.5); s.text(X(44.9),Yc(-61.3),'oscillator',10.8,INK,'end'); s.text(X(26.5),Yc(-64.3),'to the power amplifier',10.8,INK,'start'); s.text(X(33.3),Yc(-56.8),'to the mixer driver',10.8,INK,'start'); s.text(X(30.),Yc(-66.75) if bb[1]<-66.5 else Yc(-65.95),'pad resistors',10.8,INK)
    y1=26+H+46; f=o['f']/1e9
    c=Chart(s,52,y1,170,130,(25.25,26.75),(-5,-3),[25.5,26,26.5],[-5,-4.5,-4,-3.5,-3],'Frequency (GHz)','Transmission (dB)',fx=fx,fy=m); c.band(25.75,26.25,'#f3f7fd'); c.plot(f,db(o['S'][:,1,0]),RF,2.2); c.plot(f,db(o['S'][:,2,0]),LO,2.2); c.lab(25.3,-4.25,'blue: amplifier',0,0,w=400); c.lab(25.3,-4.55,'orange: mixer driver',0,0,w=400)
    c=Chart(s,284,y1,170,130,(25.25,26.75),(-40,0),[25.5,26,26.5],[-40,-30,-20,-10,0],'Frequency (GHz)','Reflection, amplifier side (dB)',fx=fx,fy=m); c.band(25.75,26.25,'#f3f7fd'); c.plot(f,db(b1['S'][:,1,1]),'#9cc3f3',2.2); c.plot(f,db(o['S'][:,1,1]),RF,2.2); c.lab(25.3,-10.5,'first layout',0,0,w=400); c.lab(25.3,-29,'resistors moved',0,0,w=400)
    c=Chart(s,514,y1,170,130,(25.25,26.75),(-40,0),[25.5,26,26.5],[-40,-30,-20,-10,0],'Frequency (GHz)','Reflection and isolation (dB)',fx=fx,fy=m); c.band(25.75,26.25,'#f3f7fd'); c.plot(f,db(o['S'][:,0,0]),RF,2.2); c.plot(f,db(o['S'][:,2,1]),IF,2.2,dash='5 3'); c.lab(25.3,-8,'solid: oscillator side',0,0,w=400); c.lab(25.3,-13,'dashed: between outputs',0,0,w=400); s.h=y1+178; s.save('p19_core')
if 'heat' in which:
    s=S(700,492,'Core board temperature and supply drop'); TA=[pickle.load(open(f'../brd/th_core_{n}.pkl','rb'))[0] for n in ('still','pad')]; R=json.load(open('../brd/thermal.json')); PL=json.load(open('/opt/k10/p/core/bd.json'))['place']; w=316; h=w*92/156; lo,hi=40,105; cm=colormaps['YlOrRd']
    for i,(T,t) in enumerate(zip(TA,('In still air at 40 °C','With a thermal pad to the housing (45 °C)'))):
        x0=20+i*344; s.text(x0,16,t,11.5,INK,'start',w=600); s.img((cm(np.clip((T-lo)/(hi-lo),0,1))[...,:3]*255).astype(np.uint8),x0,26,w,h); s.rect(x0,26,w,h,'none',INK,1); q=lambda a,b:(x0+a/156*w,26+b/92*h)
        for r,t_,dx,dy in (('U201','amplifier',26,22),('U104','oscillator',22,-12),('U603','3.3 V converter',-2,22)): a,b=q(*PL[r][:2]); s.circ(a,b,3,'none',INK,1.2); s.text(a+dx,b+dy,f'{t_} {R["still" if i==0 else "pad"]["T"][r]:.0f} °C',10.4,INK)
        if i: a,b=q(8,55); s.rect(a,b,48/156*w,19/92*h,'none',RF,1.4,0,dash='4 3')
    y2=26+h+16; bar=(cm(np.linspace(0,1,120))[None,:,:3]*255).astype(np.uint8); s.img(bar,20,y2,200,9); s.text(20,y2+23,f'{lo} °C',10.2,SUB,'start'); s.text(220,y2+23,f'{hi} °C',10.2,SUB,'end')
    V,J=pickle.load(open('../brd/dc_core33.pkl','rb')); D=json.load(open('../brd/dcir.json')); mxv=14.; yy=y2+58; w2=316; h2=w2*92/156; s.text(20,yy-10,'Drop of the 3.3 V supply, all layers on top of each other',11.5,INK,'start',w=600); U=np.full(V[0].shape,np.nan)
    for v in V: U=np.where(np.isnan(v),U,np.fmin(U,v) if True else v)
    k=~np.isnan(U); im=np.full(U.shape+(3,),246,np.uint8); cb=colormaps['viridis_r']; im[k]=(cb(np.clip(-U[k]*1e3/mxv,0,1))[:,:3]*255).astype(np.uint8); 
    from scipy.ndimage import minimum_filter
    s.img(im[::2,::2],20,yy,w2,h2); s.rect(20,yy,w2,h2,'none',INK,1); q=lambda a,b:(20+a/156*w2,yy+b/92*h2)
    for r,t_,dx,dy in (('L630','converter',6,-10),('J503','transmit array',-44,4),('J504','receive array',60,4),('U402','ADC',0,-12)): a,b=q(*PL[r][:2]); s.circ(a,b,3,'none',INK,1.2); s.text(a+dx,b+dy,t_,10.4,INK)
    bar=(cb(np.linspace(0,1,120))[None,:,:3]*255).astype(np.uint8); s.img(bar,372,yy+h2-34,200,9); s.text(372,yy+h2-11,'0',10.2,SUB,'start'); s.text(572,yy+h2-11,f'{mxv:.0f} mV',10.2,SUB,'end')
    s.text(372,yy+12,'All 192 diodes conducting, which draws\n1.9 A. The worst point is the converter chip,\n13 mV low. The first layout lost 62 mV on\na single 1 mm track; a copper area on an\ninner layer now carries the current.',10.8,SUB,'start',ls=1.45); s.h=yy+h2+10; s.save('p21_heat')
if 'sw' in which:
    z=np.load('../brd/switch.npz'); t=z['t']-20; s=S(700,230,'Diode switching'); c=Chart(s,52,34,280,140,(-10,150),(-2,4),[0,50,100,150],[-2,0,2,4],'Time (ns)','Voltage (V)',fx=fx,fy=m); c.plot(t,z['va'],LINE,1.8); c.plot(t,z['vd'],RF,2.2); c.lab(30,3.25,'driver',0,0,w=400); c.lab(30,1.65,'diode',0,0,w=400)
    c=Chart(s,400,34,280,140,(-10,150),(-20,15),[0,50,100,150],[-20,-10,0,10],'Time (ns)','Current in one diode (mA)',fx=fx,fy=m); c.plot(t,z['i']*1e3,RF,2.2); s.save('p22_switch')
if 'xchk' in which:
    s=S(700,236,'Antenna column in two solvers'); c=Chart(s,52,34,290,150,(25,27),(-40,0),[25,25.5,26,26.5,27],[-40,-30,-20,-10,0],'Frequency (GHz)','Reflection, all columns in step (dB)',fx=fx,fy=m); c.band(25.75,26.25,'#f3f7fd')
    for n,col in ((3,'#f9c7a8'),(4,'#f69d6c'),(6,LO)): o=pickle.load(open(f'../em/oe/c1_{n}.pkl','rb')); c.plot(o['f']/1e9,db(o['ref'][0]/o['inc'][0]),col,2)
    o=pickle.load(open('../em/xcol_em.pkl','rb')); c.plot(o['f']/1e9,db(o['S']),RF,2.4)
    for i,(col,t) in enumerate(((RF,'EMerge, finite elements'),(LO,'openEMS, finite differences, finest grid'),('#f69d6c','openEMS, medium grid'),('#f9c7a8','openEMS, coarse grid'))): s.line((390,48+i*21),(412,48+i*21),st=col,sw=2.4); s.text(420,52+i*21,t,10.8,INK,'start')
    s.save('p23_xchk')
if 'iso' in which:
    V=json.load(open('../em/oe_var.json')); R=json.load(open('../em/iso.json')); s=S(700,250,'Isolation between the arrays'); c=Chart(s,52,34,290,160,(25,27),(20,80),[25,25.5,26,26.5,27],[20,40,60,80],'Frequency (GHz)','Endless row: isolation (dB)',fx=fx,fy=m); c.band(25.75,26.25,'#f3f7fd')
    for n,col,t,x,y in (('plain10',LINE,'ground only',25.06,34),('win','#9cc3f3','window',26.72,48.5),('wall8',LO,'metal wall',26.3,54.5),('abs5',RF,'absorber strip',25.3,68)): c.plot(V[n]['f'],-np.array(V[n]['c']),col,2.2); c.lab(x,y,t,0,0,w=400)
    c=Chart(s,400,34,280,160,(0,45),(20,80),[0,15,30,45],[20,40,60,80],'Beam direction (°)','Full arrays: isolation, worst in the band (dB)',fx=m,fy=m)
    for n,col,t in (('plain',LINE,'ground only'),('abs',RF,'absorber strip')):
        q=-np.array(R[n]['max']); b=R[n]['beams']; c.plot(b,q,col,2.2); c.pts(b,q,col,4.5); c.lab(2,q[0]+4.5,t,0,0,w=400)
    s.save('p20_iso')
