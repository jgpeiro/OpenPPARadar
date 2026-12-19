"""core board, 4 layers: L0 = RF + parts, 1 = ground, 2 = signals/power, 3 = bottom"""
import bdh,geo as G,rt,sys,json; from bdh import *; import place_core as PC
B=Bd('core',4,1.6); C=B.C; W_,H_=PC.BW,PC.BH; r_=2.
B.d['outline']=[(r_,0),(W_-r_,0),(W_,r_),(W_,H_-r_),(W_-r_,H_),(r_,H_),(0,H_-r_),(0,r_)]; OUT=Polygon(B.d['outline'])
PL=json.load(open(B.dir+'/place.json'))
for r,(x,y,a) in PL.items(): B.put(r,*(PC.POS.get(r) or (x,y,a)))
xw,yw,_=PC.POS['WD201']; yR,yo,yT,xr=PC.yR,PC.yo,PC.yT,PC.xr; LN=[]
def line(n,*q,m=.0):
    """50 ohm line through the points, with mitred corners"""
    g=LineString(q).buffer(w5/2,cap_style=2,join_style=2)
    for a,c,d in zip(q[:-2],q[1:-1],q[2:]):
        u=lambda s,t:((t[0]-s[0])/math.dist(s,t),(t[1]-s[1])/math.dist(s,t)); p1,p2=u(c,a),u(c,d); o=(c[0]-(p1[0]+p2[0])*w5/2,c[1]-(p1[1]+p2[1])*w5/2); k=w5*1.15
        g=g.difference(Polygon([o,(o[0]+p1[0]*k,o[1]+p1[1]*k),(o[0]+p2[0]*k,o[1]+p2[1]*k)]))
    B.cu(0,n,g); B.rfnets.add(n); LN.append(LineString(q).buffer(w5/2,cap_style=2,join_style=2))
P=B.pad; xA=xw-G.WK['len'] if 'len' in G.WK else None
wkx=min(y for q in [p for k in G.WK['pads'] for p in G.WK['pads'][k]] for _,y in q.exterior.coords)   # far end of the outputs
xe=xw+wkx
line(B.net('J301','1'),(1.3,yR),P('U301',3)); line(B.net('U301','6'),P('U301',6),P('U302',2)); line(B.net('U302','9'),P('U302',9),P('U207',16))
line(B.net('J201','1'),(1.3,yT),P('U201',16)); line(B.net('U201','3'),P('U201',3),(29.5,yT)); line(B.net('WD201','2'),(30.5,yT),(xe+.01,yT))
line(B.net('WD201','3'),(xe+.01,yo-3),(xr,yo-3),(xr,yR-.5),P('U207',3)); line(B.net('WD201','1'),(xw-.05,yo),P('U104',16))
wk=uu([Polygon([(xw+v,yo-u) for u,v in q.exterior.coords]) for v in G.WK['pads'].values() for q in v])
RFP=uu([q.buffer(1.,join_style=2,cap_style=2) for q in LN]+[wk.buffer(1.4,join_style=2).buffer(1.2,join_style=2).buffer(-1.2,join_style=2)]).intersection(OUT)
body=uu([PC.obox(r,*PC.POS[r]).buffer(-.35,join_style=2) for r in ('U301','U302','U207','U201','U104')]); RFP=RFP.difference(body).difference(box(8.7,22,12.3,23.35)); RFP=uu([q for q in X(RFP) if q.area>.8])
sh=lambda q:[ext(q)]+[[(round(a,4),round(b,4)) for a,b in i.coords[:-1]] for i in q.interiors]
for q in X(RFP): B.d['keep'].append(dict(l=[0],poly=sh(q),name='RF_POCKET'))
for x_ in (29.1,30.9): B.cu(0,'GND',box(x_-.2,65.8,x_+.2,66.75)); B.via(x_,66.55,'GND')      # ground end of the optional pad resistors
# ground pins of the chips go straight into the exposed pad, which gets its own vias
for r,c in C.items():
    if r[0]!='U' or len(c['pads'])<8: continue
    x,y,a=B.d['place'][r]; big=max(c['pads'],key=lambda q:q[3]*q[4])
    ew,eh,ex,ey=big[3],big[4],big[1],big[2]
    if c['nets'].get(big[0])!='GND' or ew*eh<1.2 or big[0]==c['pads'][0][0]: continue
    t=math.radians(a); M=lambda u,v:(x+u*math.cos(t)+v*math.sin(t),y-u*math.sin(t)+v*math.cos(t))
    for q in c['pads']:
        if q is big or c['nets'].get(q[0])!='GND': continue
        pw,ph,px,py=q[3],q[4],q[1],q[2]; w_=min(pw,ph)/2*.9
        if pw>ph and abs(py-ey)+w_<=eh/2+1e-6: g=box(min(px,ex),py-w_,max(px,ex),py+w_)
        elif ph>pw and abs(px-ex)+w_<=ew/2+1e-6: g=box(px-w_,min(py,ey),px+w_,max(py,ey))
        else: continue
        g=uu([g]); B.d['copper'].append([0,'GND',[tuple(round(k,4) for k in M(u,v)) for u,v in list(g.exterior.coords)[:-1]]])
    nx,ny=max(1,int((ew-.5)/.85)+1),max(1,int((eh-.5)/.85)+1)
    if not any(q[0]==big[0] and q is not big for q in c['pads']):
        for i in range(nx):
            for j in range(ny): B.via(*M(ex+(i-(nx-1)/2)*.85,ey+(j-(ny-1)/2)*.85),'GND')
B.d['bonly']+=[['MountingHole','MountingHole_3.2mm_M3',f'H{i+1}',x,y,0] for i,(x,y) in enumerate(PC.HOLES)]
IN=OUT.buffer(-.4); B.d['zones']=[[l,'GND',ext(IN),.2,0,f'GND L{l+1}'] for l in range(4)]
# wide 3.3 V path from the converter to the array connectors, which draw up to 1.9 A
B.d['zones']+=[[2,'+3V3',ext(box(91,60.6,131.5,90.3)),.2,1,'+3V3 to the arrays'],[0,'+3V3',ext(box(125.6,59.2,130.8,62.4)),.2,1,'+3V3 at L630']]
for x_ in (126.2,127.,127.8,128.6,129.4,130.2): B.via(x_,61.3,'+3V3')
F=[]
def fence(p,pitch=.85,dr=.25,di=.5,hh=.5): F.append(dict(p=[list(map(float,q)) for q in p],pitch=pitch,dr=dr,di=di,hh=hh))
for q in X(RFP.buffer(.35,join_style=2).buffer(.3,join_style=2).buffer(-.3,join_style=2)):
    for k in X(q.exterior.intersection(OUT.buffer(-.5))): k.length>1 and fence(list(k.coords))
    for i in q.interiors: fence(list(i.coords))
B.d['fence']=F; B.d['stitch']=[2.2,.3,.6]; B.d['via']=[.2,.45]
B.d['mask']=[['F',sh(q)] for q in X(RFP.buffer(.6,join_style=2).intersection(OUT).difference(body))]
B.d['novia']=[]
T=B.d['text']
for t,x,y,s,*a in (('OpenPPARadar  core board  rev C',24,88.6,1.3,0),('RX IN 26 GHz',12,16.6,.9,0),('TX OUT 26 GHz',12.5,60.4,.9,0),('Ethernet',137,27.2,.9,0),('12 V',133.5,74.5,.9,0),('Transmit array',97,80.6,.8,0),('Receive array',110,80.6,.8,0)): T.append([t,x,y,s,'F',a[0]])
T.append(['OpenPPARadar  core board  rev C   CERN-OHL-S-2.0',45,88.,1.3,'B',0])
PWR=['+12V','+10V5','+6V0','+5V','+5V_RF','+5V5_PA','+3V3','+3V3A','+1V8A','+2V0','-4V5']
wide=set()
for r in ('U601','U602','U603'): wide|={C[r]['nets'][p] for p in '3456' if p in C[r]['nets']}
for r in ('F601','D601','L610','L620','L630','Q201','J601'): wide|=set(C[r]['nets'].values())
wide-={'GND'}; PWR+=[n for n in wide if n not in PWR and 'unconnected' not in n]
def W(n):
    if n in ('+12V','+5V','+6V0','+3V3','+5V5_PA') or n in wide: return [1.,.6,.4,.25]
    if n in PWR: return [.5,.3,.2]
    if n=='GND': return [.4,.25,.2]
    if 'ETH2' in n: return [.3,.2]
    return [.15]
B.d['twin']=['+12V','+6V0','+5V','+3V3','+5V5_PA']+sorted(wide-{'+12V','+6V0','+5V','+3V3','+5V5_PA'})
B.save(); ce=['+5V','+3V3']; json.dump(dict(nets=sorted(B.rfnets),cl=.125,classes=[['Power',.5,[n for n in PWR if n not in B.rfnets]]]),open(B.dir+'/rf.json','w'))
if __name__=='__main__' and len(sys.argv)>1:
    skip=set(B.rfnets); al=OUT.buffer(-.5); rfz=RFP.buffer(.95,join_style=2).difference(body.buffer(.3)); al0=al.difference(RFP.buffer(.15))
    R,f=rt.run(B.dir,W_,H_,[0,2,3],W,{0:al0,2:al,3:al},planes={'GND':al},skip=skip,cl=.125,novia=rfz,edge=al,iters=34,layercost=[10,11,10],viacost=int(sys.argv[2]) if len(sys.argv)>2 else 130,prefix=sys.argv[3] if len(sys.argv)>3 else '',tmax=500)
