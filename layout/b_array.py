"""array board, 6 layers: L0 = RF side ... L5 = antenna side"""
import bdh,geo as G,rt,sys,json; from bdh import *
B=Bd('array',6,1.18); C=B.C; W_,H_=124.,80.; cx0=62.; xs=[cx0+(i-7.5)*6 for i in range(16)]; yp=27.; OUT=box(0,0,W_,H_); r_=2.
out=[(r_,0),(W_-r_,0),(W_,r_),(W_,H_-r_),(W_-r_,H_),(r_,H_),(0,H_-r_),(0,r_)]; B.d['outline']=out; OUT=Polygon(out)
yo=yp+G.PINL; yi=yo+G.CH; yt=yi+1.2; yw=yt-G.WK['top']; yd=yw+G.YCUT
for k,c in enumerate(xs):
    lx=c+G.XO; B.channel(k+1,lx,yi); B.put(f'ANT{k+1}',c,yp); n=B.net(f'TL{100*(k+1)+1}','1'); B.rfnets|={n,B.net(f'ANT{k+1}','1')}
    for q in G.jog(yt+.02,yi+.6,yi-.02,c,lx): B.cu(0,n,q)
    K=100*(k+1); t=lambda b,j:K+2*b+j+1          # bit b: 0=180,1=90,2=45; j: 0=A,1=B
    for i,(b,j) in enumerate(((0,0),(0,1),(1,0),(1,1),(2,0),(2,1))): B.put(f'R{t(b,j)}',c-2.5+i,21.9,90)
    for b in range(3): B.put(f'C{K+b+1}',c-2+2*b,19.6,90)
for x,i in ((11,1),(113,2)): B.d['bonly'].append(['ppar','ANT_DUMMY',f'AD{i}',x,yp,0])
for i in range(8): x=cx0+G.XW[i]; B.put(f'WD{i+1}',x,yw); B.put(f'R{i+1}',x,yw+G.WK['res'][1]); B.rfnets.add(B.net(f'WD{i+1}','1'))
B.put('DIV1',cx0,yd); B.put('J1',cx0,H_,0); n=B.net('DIV1','1'); B.rfnets.add(n); B.cu(0,n,box(cx0-w5/2,yd-.02,cx0+w5/2,H_-2.))
for j in range(6):
    g=22+16*j; a=B.net; B.put(f'U{2*j+2}',g-3.0,13.95,270); B.put(f'U{2*j+1}',g+3.9,13.95,270); B.put(f'C{31+2*j}',g+3.9,9.35,0); B.put(f'C{32+2*j}',g-.4+(1.3 if j==3 else 0),9.2,0)
B.put('J2',64,4.6,90); B.put('U21',48,5.,0); B.put('R21',70.,3.,90)
B.put('U22',36,4.5,0); [B.via(36,4.5+d,'GND') for d in (-.85,0,.85)]; B.put('C21',31.2,3.2,90); B.put('C22',31.6,6.8,90); B.put('C23',40.6,3.2,90); B.put('C24',40.8,6.6,90); B.put('R22',36,1.6,0); B.put('R23',36,7.6,0)
B.put('C25',73.,4.5,90); B.put('C26',76.,4.5,90); B.put('C27',71.,6.2,90)
hs=[(5,5),(119,5),(5,75),(119,75),(5,40),(119,40),(62,61),(20,73.5),(104,73.5)]; B.d['bonly']+=[['MountingHole','MountingHole_2.7mm_M2.5',f'H{i+1}',x,y,0] for i,(x,y) in enumerate(hs)]
# pockets of the lid
dv=uu([translate(q,cx0,yd) for v in G.DIV['pads'].values() for q in v]+[translate(q,cx0+x,yw) for x in G.XW for v in G.WK['pads'].values() for q in v]+[q for k,c in enumerate(xs) for q in G.jog(yt,yi+.6,yi-.3,c,c+G.XO)])
dv=dv.buffer(1.5,join_style=2).intersection(box(0,yi-.01,W_,H_)); pins=[box(c+G.XO+G.CBB[0],yp-2.5,c+G.XO+G.CBB[2],yo+.01) for c in xs]
RFP=uu([dv,box(cx0-1.3,yd-1,cx0+1.3,H_)]+B.pockets+pins).buffer(.6,join_style=2).buffer(-.6,join_style=2) if 0 else uu([dv.buffer(.8,join_style=2).buffer(-.8,join_style=2),box(cx0-1.3,yd-1,cx0+1.3,H_)]+B.pockets+pins)
RFP=uu([q for q in X(RFP) if q.area>1]).buffer(.002).buffer(-.002); RFP=uu([Polygon(q.exterior,[i for i in q.interiors if Polygon(i).area>6]) for q in X(RFP)])
for q in X(RFP): B.d['keep'].append(dict(l=[0],poly=[ext(q)]+[[(round(a,4),round(b,4)) for a,b in i.coords[:-1]] for i in q.interiors],name='RF_POCKET'))
IN=OUT.buffer(-.4); ANTA=box(8,yp-22.2,116,yp+24.8)
B.d['zones']=[[0,'GND',ext(IN),.2,0,'GND L6'],[1,'GND',ext(IN),.2,0,'GND L5'],[2,'+3V3',ext(IN.intersection(box(0,0,W_,20.6))),.2,0,'+3V3 L4'],[2,'GND',ext(IN.intersection(box(0,20.9,W_,H_))),.2,0,'GND L4'],[3,'GND',ext(IN),.2,0,'GND L3'],[4,'GND',ext(IN),.2,0,'GND L2']]
L1g=IN.difference(ANTA.buffer(1.,join_style=2)); B.d['zones']+=[[5,'GND',[ext(q)]+[[(a,b) for a,b in i.coords[:-1]] for i in q.interiors],.3,0,'GND L1'] for q in X(L1g)]
F=[]
def fence(p,pitch=.85,dr=.25,di=.45,hh=.5,**k): F.append(dict(p=[list(map(float,q)) for q in p],pitch=pitch,dr=dr,di=di,hh=hh,**k))
WX=[(xs[0]-3)]+[c+3 for c in xs]; wo=(G.CBB[2]+G.CBB[0]+2*G.XO)/2          # middle of the walls between the pockets
for x in WX: fence([(x+wo,yp-2.2),(x+wo,yi-.25)],.8,cl=.125)
lid=uu([RFP.buffer(.35,join_style=2)]); 
for q in X(lid):
    fence(list(q.exterior.coords)); [fence(list(i.coords)) for i in q.interiors]
for c in xs: fence([(c-1.2,yp-2.75),(c+1.2,yp-2.75)],.8,cl=.125); fence([(c-.9,yp+3.6),(c+1.5,yp+3.6)],.8,cl=.125)
fence([(xs[0]-2.4,yp-2.85),(xs[-1]+2.4,yp-2.85)],.8,cl=.125) if 0 else None
B.d['fence']=F; B.d['stitch']=[2.,.25,.5]; B.d['via']=[.2,.45]
B.d['novia']=[ext(translate(Polygon(list(G.ANT['patch'].buffer(.12,join_style=2).exterior.coords)),x,yp)) for x in [11,113]+xs]
B.d['mask']=[['F',[ext(q)]+[[(a,b) for a,b in i.coords[:-1]] for i in q.interiors]] for q in X(RFP.buffer(.62,join_style=2).intersection(OUT))]+[['B',[ext(ANTA)]]]
B.d['text']=[['OpenPPARadar  array board  rev C',26,77.5,1.3,'F',0],['16 columns x 7 patches, 3-bit PIN phase shifters, 26 GHz',99,77.8,.8,'F',0],['OpenPPARadar  array board  rev C  antenna side',91,77.4,1.2,'B',0],['CERN-OHL-S-2.0',32,77.4,1.,'B',0],['To core board',64,9.7,.7,'F',0]]+[[str(i+1),c-1.,18.35,.6,'F',0] for i,c in enumerate(xs)]
B.save(); pw=['-1V7']; json.dump(dict(nets=sorted(B.rfnets),cl=.12,classes=[]),open(B.dir+'/rf.json','w'))
if __name__=='__main__' and len(sys.argv)>1:
    skip=set(B.rfnets)|{'GND'} if 0 else set(B.rfnets); al=OUT.buffer(-.5); top=al.intersection(box(0,0,W_,yp-3.3)); cav=uu([box(c-1.85,yp-2.6,c+1.85,yp+3.3) for c in xs]); wl=uu([box(x+wo-.42,yp-3.,x+wo+.42,yi+.5) for x in WX])
    al3=al.intersection(box(0,0,W_,yi+1)).difference(uu([cav,wl])); W=lambda n:[.3,.2,.15] if n in('-1V7','+3V3') else ([.25,.15] if n=='GND' else [.125])
    R,f=rt.run(B.dir,W_,H_,[0,2,3],W,{0:top,2:al3.intersection(box(0,21.1,W_,H_)),3:al3},planes={'GND':al,'+3V3':al.intersection(box(0,0,W_,20.2))},skip=skip,cl=.125,novia=uu([Polygon(p) for p in B.d['novia']]+[RFP.buffer(.95,join_style=2)]),edge=al,iters=45,layercost=[10,11,10],viacost=160)
