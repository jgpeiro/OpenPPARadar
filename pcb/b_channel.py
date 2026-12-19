"""channel test board, 6 layers: L0 = RF side ... L5 = antenna side"""
import bdh,geo as G,rt,sys,json; from bdh import *
B=Bd('channel',6,1.18); C=B.C; YB=64.; W_=112.; JF='EL_2.92mm_Samtec_292'
inv={}; [inv.setdefault(n,[]).append((r,p)) for r,c in C.items() for p,n in c['nets'].items()]
J=lambda n:next(r for r,p in inv[n] if r[0]=='J' and p=='1')
out=[(0,20.584),(17,20.584),(17,0),(71,0),(71,44),(98,44),(98,42.24),(W_,42.24),(W_,YB),(0,YB)]; B.d['outline']=out; OUT=Polygon(out)
line=lambda x,y0,y1:box(x-w5/2,min(y0,y1),x+w5/2,max(y0,y1)); sep=.5; PK=[]
def launch(x,y,up=False): PK.append(box(x-1.3,y-12 if not up else y-.0,x+1.3,y+0 if not up else y+12))
# 1 channel between connectors
l1=9.; yi=YB-10.; yo=B.channel(1,l1,yi); n=B.net('TL101','1'); B.put(J(n),l1,YB,0); B.cu(0,n,line(l1,yi,YB-2.0)); n=B.net('PS103','2'); B.put(J(n),l1,yo-10,180); B.cu(0,n,line(l1,yo,yo-8.0))
# 2 channel with column
cx=40.; l2=cx+G.XO; yo2=B.channel(2,l2,yi); n=B.net('TL201','1'); B.put(J(n),l2,YB,0); B.cu(0,n,line(l2,yi,YB-2.)); yp=yo2-G.PINL; B.put('ANT1',cx,yp)
# 3 column alone
c3=60.; B.put('ANT2',c3,yp); n=B.net('ANT2','1'); l3=c3+G.XO; B.put(J(n),l3,YB,0); B.cu(0,n,line(l3,yp+G.PINL-.02,YB-2.)); B.rfnets.add(n)
for i,x in enumerate((cx-6,cx+6,c3-6,c3+6)): B.d['bonly'].append(['ppar','ANT_DUMMY',f'AD{i+1}',x,yp,0])
# 4-6 calibration
for t,x,L in (('TL3',78.,10.),('TL1',91.,20.),('TL2',104.5,21.76)):
    B.put(t,x,YB-L/2); n=B.net(t,'2') if C[t]['nets']['2'] in inv and any(r[0]=='J' for r,_ in inv[B.net(t,'2')]) else None
    a=B.net(t,'1'); e=.02; ja=J(a)
    # pad 1 is at the top of the footprint, pad 2 at the bottom
    if L>10: B.put(J(B.net(t,'2')),x,YB,0); B.put(ja,x,YB-L,180); B.rfnets|={a,B.net(t,'2')}
    else: B.put(t,x,YB-L/2,180); B.put(ja,x,YB,0); B.rfnets.add(a)
B.rfnets|={B.net('TL101','1'),B.net('TL201','1'),B.net('PS103','2'),B.net('ANT1','1')}
# lines from the connectors are open pockets too
g=1.2; LN=[line(l1,yi-.01,YB),line(l1,yo+.01,yo-10),line(l2,yi-.01,YB),line(l3,yp+G.PINL,YB)]+[line(x,YB,YB-L) for x,L in ((78.,10.),(91.,20.),(104.5,21.76))]
pins=[box(c+G.CBB[0]+G.XO,yp-2.5,c+G.CBB[2]+G.XO,yp+G.PINL+.01) for c in (cx,c3)]
RFP=uu(B.pockets+[q.buffer(g,join_style=2) for q in LN]+pins).intersection(OUT)
B.d['keep'].append(dict(l=[0],poly=[ext(X(RFP)[0])],name='x')) if 0 else None
for q in X(RFP): B.d['keep'].append(dict(l=[0],poly=[ext(q)]+[[(a,b) for a,b in i.coords[:-1]] for i in q.interiors],name='RF_POCKET'))
# control parts between the sites
for r,y in (('JP1',6.),('JP2',16.),('JP3',26.),('J20',36.)): B.put(r,21.,y,0)
B.put('C1',21.5,47.5,0); B.put('C2',21.5,50.5,0); B.put('C3',21.5,53.5,0)
for k,x0 in ((1,25.2),(2,31.)):
    for i,t in enumerate((2,1,0)):                         # bits from top: 45, 90, 180
        y=9+i*11.; K=100*k; B.put(f'R{K+2*t+2}',x0,y,0); B.put(f'R{K+2*t+1}',x0,y+3.4,0); B.put(f'C{K+t+1}',x0,y+1.7,0)
B.d['bonly']+= [['MountingHole','MountingHole_2.7mm_M2.5',f'H{i+1}',x,y,0] for i,(x,y) in enumerate(((20.5,59.),(48.5,59.5),(68,59.5),(27,59.),(78,48.5)))]
IN=OUT.buffer(-.4); L2=IN; A=uu([box(c-9,yp-22,c+9,yp+24.5) for c in (cx,c3)])
B.d['zones']=[[0,'GND',ext(IN),.2,0,'GND L6'],[1,'GND',ext(IN),.2,0,'GND L5'],[2,'GND',ext(IN),.2,0,'GND L4'],[3,'GND',ext(IN),.2,0,'GND L3'],[4,'GND',ext(IN),.2,0,'GND L2']]+[[5,'GND',[ext(q)]+[[(a,b) for a,b in i.coords[:-1]] for i in q.interiors],.3,0,'GND L1'] for q in X(IN.difference(A.buffer(1.)))]
F=[]
def fence(p,pitch=.9,dr=.25,di=.5,hh=.5): F.append(dict(p=[list(map(float,q)) for q in p],pitch=pitch,dr=dr,di=di,hh=hh))
for q in X(RFP.buffer(.35,join_style=2)): 
    for k in X(q.exterior.intersection(OUT.buffer(-.5))): fence(list(k.coords))
for c in (cx,c3):
    for xx in (c-3,c+3): fence([(xx,yp-4),(xx,yp+24)],.8)
    yy=yp-3.74+1.34-1.34; fence([(c-2.4,yp-2.4),(c+2.4,yp-2.4)],.8); fence([(c-.7,yp+3.55),(c+2.4,yp+3.55)],.8)
B.d['fence']=F; B.d['stitch']=[2.,.25,.5]; B.d['via']=[.2,.45]
am=uu([box(c-9,yp-22,c+9,yp+24.5) for c in (cx,c3)]); B.d['mask']=[['F',[ext(q)]] for q in X(RFP.buffer(.6,join_style=2).intersection(OUT).difference(Polygon()))]+[['B',[ext(q)]] for q in X(am)]
B.d['novia']=[ext(translate(Polygon(list(G.ANT['patch'].buffer(.2).exterior.coords)),x,yp)) for x in (cx-6,cx,cx+6,c3-6,c3,c3+6)]
T=B.d['text']
for t,x,y,s,*a in (('1 CHANNEL',3.2,40,1.,90),('2 CHANNEL + COLUMN',35.3,42,1.,90),('3 COLUMN',54.5,52,1.,90),('6 OPEN',75.2,55,.9,90),('4 THROUGH',88,54,.9,90),('5 LINE',101.5,54,.9,90),('45',17.9,8.5,.9,90),('90',17.9,18.5,.9,90),('180',17.9,28.5,.9,90),('+3V3',23.6,36,.7,0),('GND',23.6,38.5,.7,0),('-1V7',24.2,41.2,.7,0),('OpenPPARadar  channel test board  rev C',44,1.6,1.,0)): T.append([t,x,y,s,'F',a[0]])
T.append(['OpenPPARadar  channel test board  rev C  antenna side',44,1.6,1.,'B',0]); T.append(['CERN-OHL-S-2.0',88,58.,1.,'B',0])
B.save(); json.dump(dict(nets=sorted(B.rfnets)),open(B.dir+'/rf.json','w'))
if __name__=='__main__' and len(sys.argv)>1:
    skip=set(B.rfnets)|{'GND'}; al=OUT.buffer(-.5); rfz=RFP.buffer(.95,join_style=2)
    pads=uu([Polygon(p).buffer(.4) for o in json.load(open(B.dir+'/copper.json')) if o['l']==0 and o['ref'][:1] in 'RC' for p in o['p']])
    al0=al.difference(rfz); cav=uu([translate(box(*G.ANT['cav']),c,yp) for c in (cx,c3)]); al2=al.difference(cav.buffer(.1)); W=lambda n:[.4,.25] if n in('+3V3','-1V7') else [.15]
    R,f=rt.run(B.dir,W_,YB,[0,2,3],W,{0:al0,2:al2,3:al2},planes={'GND':al},skip=skip,cl=.15,novia=uu([Polygon(p) for p in B.d['novia']]+[rfz]),edge=al,iters=40)
