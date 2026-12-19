import sys; sys.path.insert(0,'.'); from lib import *
import json; from matplotlib import colormaps
Y=json.load(open('../calc/system.json')); m=lambda v:str(v).replace('-','−')
z=np.load('../calc/range.npz'); s=S(700,262,'Range'); c=Chart(s,52,34,400,180,(50,2000),(0,60),[50,100,200,500,1000,2000],[0,10,20,30,40,50,60],'Range (m)','Signal-to-noise ratio in one beam dwell (dB)',log=True,fx=str)
for n,col in (('Car',LO),('Person',RF),('Small drone',IF)): c.plot(z['r'],z[n],col,2.2)
c.limit([(50,21),(2000,21)]); s.text(58,c.Y(21)+14,'21 dB: detected in 9 of 10 looks',10.4,INK,'start')
for i,(n,col,d) in enumerate((('Car',LO,'10 m²'),('Person',RF,'1 m²'),('Small drone',IF,'0.01 m²'))):
    r=Y['range'][n]['r']; s.circ(c.X(r),c.Y(21),4,col,'#fff',1.4); yy=62+i*50; s.line((482,yy-4),(502,yy-4),st=col,sw=2.4); s.text(508,yy,f'{n}, {d}',11.2,INK,'start',w=600); s.text(508,yy+14,f'{round(r,-1):.0f} m straight ahead',10.6,SUB,'start'); s.text(508,yy+27,f'{round(r*10**(-Y["scan45"]/40),-1):.0f} m at 45°',10.6,SUB,'start')
s.save('p11_range'); print({n:(Y['range'][n]['r'],Y['range'][n]['r']*10**(-Y["scan45"]/40)) for n in Y['range']})
# ---- scene
q=np.load('../calc/scene.npz'); Q=json.load(open('../calc/scene.json')); W,H=700,372; s=S(W,H,'Simulated scene'); R=q['R']; bm=q['beams']; P=q['ppi']
cx,cy,k=210,322,250/420.; n=int(330*2); yy,xx=np.mgrid[0:330,0:402]; X=xx-cx+0; D=cy-30-yy+0; D=(292-yy); r=np.hypot(X,D)/k; a=np.degrees(np.arctan2(X,D)); ok=(r<420)&(abs(a)<46.5)
ub=np.sin(np.radians(bm)); ia=np.interp(np.sin(np.radians(a)),ub,np.arange(21)); ir=np.interp(r,R,np.arange(len(R))); from scipy.ndimage import map_coordinates
v=map_coordinates(P,[ia,ir],order=1); im=(colormaps['magma'](np.clip((v-5)/50,0,1))[...,:3]*255).astype(np.uint8); im[~ok]=255; s.img(im,0,30,402,330); s.text(12,16,'Strongest echo in each direction',11.5,INK,'start',w=600)
for rr in (100,200,300,400):
    p=[(cx+rr*k*np.sin(np.radians(t)),322-rr*k*np.cos(np.radians(t))) for t in np.linspace(-46.5,46.5,60)]; s.line(*p,st='#bdbdbd',sw=.6); s.text(p[0][0]-3,p[0][1]+10,f'{rr} m',10,SUB,'end')
lab={'Person':'walking person','Car':'car','Small drone':'drone','Van':'van','Person 2':'second person'}
for i,t in enumerate(Q['t']):
    xx_,yy_=cx+t[4]*k*np.sin(np.radians(t[5])),322-t[4]*k*np.cos(np.radians(t[5])); s.circ(xx_,yy_,8,'none','#fff',1.6); L_=i in(0,1); s.text(xx_+(-12 if L_ else 12),yy_+4,lab[t[0]],10.6,'#fff','end' if L_ else 'start',w=600) if i not in(0,2) else (s.line((xx_+8,yy_),(cx+abs(322-yy_)*1.054+2,yy_),st='#fff',sw=1),s.line((cx+abs(322-yy_)*1.054+2,yy_),(312,yy_),st=INK,sw=1),s.text(316,yy_+4,lab[t[0]],10.6,INK,'start',w=600))
x0,w,y0,h=446,232,40,250; rd=q['rd']; V=q['V']; s.text(446,16,f'Range and speed in the beam at {bm[int(q["k"])]:.0f}°',11.5,INK,'start',w=600); j=R<=420
im=(colormaps['magma'](np.clip((rd[:,j]-0)/50,0,1))[...,:3]*255).astype(np.uint8); im=im.transpose(1,0,2)[::-1]; vm=abs(V)<=20; s.img(im[:,vm],x0,y0,w,h); VX=lambda v:x0+(v+20)/40*w; RY=lambda r_:y0+h-r_/420*h
for v in (-20,-10,0,10,20): s.text(VX(v),y0+h+16,m(v),10.5,SUB)
for r_ in (0,100,200,300,400): s.text(x0-6,RY(r_)+4,r_,10.5,SUB,'end')
s.text(x0+w/2,y0+h+32,'Speed (m/s), positive is approaching',11,SUB); s.text(x0-30,y0-8,'Range (m)',10.6,SUB,'start')
s.circ(VX(1.2),RY(120),8,'none','#fff',1.6); s.text(VX(1.2)+12,RY(120)+4,'walking person',10.6,'#fff','start',w=600); s.circ(VX(8),RY(390),8,'none','#fff',1.6); s.text(VX(8)-12,RY(390)+4,'van',10.6,'#fff','end',w=600); s.text(VX(0)-8,RY(225),'ground echoes\nand wall: speed 0',10.4,'#fff','end')
n=160
for i in range(n): s.rect(446+i*232/n,338,232/n+.5,7,'#%02x%02x%02x'%tuple(int(255*u) for u in colormaps['magma'](i/(n-1))[:3]),'none',0)
s.text(446,359,'0 dB',10.2,SUB,'start'); s.text(678,359,'50 dB over noise',10.2,SUB,'end'); s.save('p12_scene')
# ---- processing
s=S(700,196,'Signal processing'); L=[('Samples','1024 per sweep,\nI and Q',IF),('Correct','offset, balance\nof I and Q',IF),('Range FFT','window, 511\nrange cells',RF),('Speed FFT','128 sweeps,\n0.7 m/s cells',RF),('Detect','local noise,\nthreshold',RF),('Angle','compare\nneighbour beams',RF),('Plots','range, speed,\nangle, strength',CT)]
w=88;g=12.6
for i,(t,u,c_) in enumerate(L):
    x=4+i*(w+g); s.box(x,44,w,66,t,c_,u,size=11.2); i and s.arrow((x-g,77),(x,77),st=INK)
s.line((4,28),(4+2*w+g,28),st=SUB,sw=1); s.text(4+w+g/2,20,'FPGA or PC',10.6,SUB); s.line((4+2*(w+g),28),(4+7*w+6*g,28),st=SUB,sw=1); s.text(4+4.5*(w+g),20,'PC first (Python); FPGA later if needed',10.6,SUB)
s.box(4+w+g,146,w*5+4*g,36,'Calibration tables',DC,'gain and phase of every column and phase state; I/Q balance; beam angles',size=11.2); [s.arrow((4+q*(w+g)+w/2,146),(4+q*(w+g)+w/2,112),st=DC) for q in (1,5)]; s.save('p13_proc')
# ---- plan
s=S(700,236,'Work plan'); L=[('A','Design document','revision C',RF,1),('B','Field models','boards and both\narrays done',RF,0),('C','Channel board','layout done;\nbuild first',LO,0),('D','Array board','layout done;\nbuild after C',LO,0),('E','Core board','layout done;\nbuild after C',LO,0),('F','Integration','beams, calibration,\nlicensed field test',IF,0)]
w=104;g=14.6
for i,(k_,t,u,c_,dn) in enumerate(L): x=2+i*(w+g); s.box(x,30,w,78,t,c_,u,size=10.6); i and s.arrow((x-g,69),(x,69),st=INK)
s.text(2,18,'Work packages',11.5,INK,'start',w=600); T_=[('Budgets','Python, own solvers'),('3D fields','EMerge, openEMS'),('Circuits','ngspice'),('Schematics, board','KiCad'),('Logic','Yosys, nextpnr'),('Housing','FreeCAD')]
s.text(2,140,'Open-source tools',11.5,INK,'start',w=600)
for i,(t,u) in enumerate(T_): x=2+i*(w+g); s.box(x,152,w,48,t,CT,u,size=10.4)
s.save('p14_plan')
