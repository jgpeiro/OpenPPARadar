import sys; sys.path.insert(0,'.'); from lib import *
import json,pickle,cv2; from matplotlib import colormaps
A=json.load(open('../calc/array.json')); Z=np.load('../calc/array.npz'); G=json.load(open('../em/gain.json'))
m=lambda v:str(v).replace('-','−')
# ---- beams
s=S(700,262,'Array patterns'); c=Chart(s,44,40,292,166,(-90,90),(-40,2),[-90,-45,0,45,90],[-40,-30,-20,-10,0],'Azimuth angle (°)','One way, 3-bit phase (dB)',fx=m,fy=m)
p0=Z['p0'].max(); cols={'0':RF,'-15':'#9cc3f3','15':'#9cc3f3','30':'#9cc3f3','-30':'#9cc3f3','-45':'#9cc3f3','45':LO}
for t in ('-45','-30','-15','15','30','0','45'): c.plot(Z['th'][::4],10*np.log10(Z['p'+t]/p0+1e-9)[::4],cols[t],2 if t in('0','45') else 1.3)
s.text(44,14,'Seven of the 21 beams',11.5,INK,'start',w=600); c.lab(0,0,'0°',-18,-3); c.lab(45,-2,'45°',5,-3)
import importlib; sys.path.insert(0,'../calc'); import arr
OO=np.arange(16)/16*np.pi/4; off={int(a[0]):a[1:].astype(int) for a in np.load('../calc/offsets.npy')}; t0=-31
best=max(range(-45,46),key=lambda t:arr.feat(arr.pat(t,3)**2)[2]); i,j=off[best]; same=arr.pat(best,3)**2; opt=arr.pat(best,3,off=OO[i])*arr.pat(best,3,off=OO[j])
c=Chart(s,398,40,292,166,(-90,90),(-60,2),[-90,-45,0,45,90],[-60,-40,-20,0],'Azimuth angle (°)','Transmit and receive together (dB)',fx=m,fy=m); D=Z['th'][::4]
c.plot(D,10*np.log10(same/same.max()+1e-9)[::4],LO,1.5); c.plot(D,10*np.log10(opt/opt.max()+1e-9)[::4],RF,2); s.text(398,14,f'Beam at {m(best)}°, the worst case',11.5,INK,'start',w=600)
s.line((398,254),(416,254),st=LO,sw=2); s.text(421,258,'same rounding',10.6,INK,'start'); s.line((520,254),(538,254),st=RF,sw=2); s.text(543,258,'rounding chosen per beam',10.6,INK,'start')
print(best,arr.feat(same)[2],arr.feat(opt)[2]); s.save('p03_beams')
# ---- column
C=pickle.load(open('../em/col7.pkl','rb')); E=pickle.load(open('../em/embed.pkl','rb')); q=C[.125]; mp=C['map']
def raster(v,cm,lo,hi,sc=1): v=np.clip((v-lo)/(hi-lo),0,1); return (colormaps[cm](v)[...,:3]*255).astype(np.uint8)
s=S(700,430,'Antenna column'); x,y,Ez=np.asarray(mp['x'])*1e3,np.asarray(mp['y'])*1e3,np.nan_to_num(np.asarray(mp['Ez']))
if abs(x[0,0]-x[1,0])<1e-9: Ez=Ez.T; x,y=x.T,y.T
# rows = x, cols = y
ph=np.exp(-1j*np.angle((Ez**2).sum())/2); F=np.real(Ez*ph); F=np.vstack([F[::-1],F]) if x[0,0]<x[-1,0] else np.vstack([F,F[::-1]]); mx=np.percentile(abs(F),99.3); H=lambda y_:20+(y_-y.min())/(y.max()-y.min())*660
hgt=660/(y.max()-y.min())*6; s.text(20,14,'Field under the copper at one instant, one column',11.5,INK,'start',w=600); s.img(raster(F,'RdBu_r',-mx,mx),20,24,660,hgt); 
p=q['p']; 
for i,yc in enumerate(q['yc']):
    L=p['Lc'] if i==3 else p['Lp']; k=660/(y.max()-y.min()); s.rect(H(yc-L/2),24+hgt/2-1.7*k,L*k,3.4*k,'none',INK,1)
    if i<6: n_=p['Lc'] if i+1==3 else p['Lp']; a=yc+L/2; b=q['yc'][i+1]-n_/2; s.rect(H(a),24+hgt/2-p['wl']/2*k,(b-a)*k,p['wl']*k,'none',INK,.8)
s.circ(H(p['yo']),24+hgt/2,4,'#fff',INK,1.4); s.line((H(p['yo']),24+hgt/2+4),(H(p['yo']),24+hgt+10)); s.text(H(p['yo']),24+hgt+22,'feed pin from the back of the board',10.6,INK)
top=24+hgt+62
c=Chart(s,44,top,176,180,(25,27),(-30,0),[25,25.5,26,26.5,27],[-30,-20,-10,0],'Frequency (GHz)','Reflection (dB)',fx=lambda v:f'{v:g}',fy=m); c.band(25.75,26.25,'#f3f7fd'); c.plot(q['f']/1e9,20*np.log10(abs(q['S'])),RF); c.pts(q['f']/1e9,20*np.log10(abs(q['S'])),RF,2.6)
e=[w for w in q['E']][1]; c=Chart(s,278,top,176,180,(-60,60),(-30,2),[-60,-30,0,30,60],[-30,-20,-10,0],'Elevation (°)','Pattern, up and down (dB)',fx=m,fy=m); u=np.degrees(np.arcsin(e['u'])); c.plot(u,10*np.log10(e['q']/e['q'].max()+1e-9),RF)
c=Chart(s,512,top,176,180,(0,60),(-30,0),[0,15,30,45,60],[-30,-20,-10,0],'Beam angle (°)','Reflection while scanning (dB)',fy=m); a=np.array(G['act']); c.band(0,45,'#f3f7fd'); c.plot(a[:,0],a[:,1],RF); c.pts(a[::3,0],a[::3,1],RF,2.6)
s.save('p04_column'); print('elev',e['pk'],e['bw'],e['sll'])
