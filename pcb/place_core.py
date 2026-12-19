"""placement of the core board: RF chain, chips and connectors by hand, small parts by annealing"""
import json,sys,subprocess,re,numpy as np; from shapely.geometry import box,Point,Polygon; from shapely.ops import unary_union as uu; from shapely import contains_xy
C=json.load(open('/opt/k10/p/core/parts.json')); BW,BH=156.,92.; yR,yo,yT=24.,62.,65.; xr=32.
POS={'J301':(0,yR,270),'U301':(10.5,yR-.25,0),'U302':(17.5,yR,0),'U207':(25.5,yR-.75,180),'J201':(0,yT,270),'U201':(18,yT-.25,180),'R202':(30,yT,180),'R203':(30.9,yT+.53,270),'R204':(29.1,yT+.53,270),'WD201':(42,yo,90),'R201':(42-2.34,yo,90),'U104':(47.5,yo-.25,180),'R119':(47.25,58.75,90),
 'U101':(59.5,63.2,0),'U401':(42.5,37,0),'U402':(62,34,90),'J501':(86,40,0),'J502':(130.2,10,0),'J601':(142.4,79.5,180),'J503':(97,84.6,90),'J504':(109.5,84.6,90),'J505':(120.5,87.5,90),'D602':(134.5,82.6,90)}
HOLES=[(4,4),(4,88),(76.4,4),(75.9,88),(151.5,31.5),(136,66.5)]
RFL=uu([box(0,yR-1.6,27.8,yR+1.4),box(0,yT-1.5,39,yT+1.2),box(26.5,yR-1.7,xr+1.4,yR+.8),box(xr-1.3,yR-1.7,xr+1.3,yo-1.8),box(xr-1.3,yo-4.4,48,yo+4.3),box(38,57.8,44,66.5)])
REG=dict(LN=box(2.5,2.5,33.3,21.8),IF=box(2.5,26.2,30.4,54.5),TX=uu([box(2.5,66.9,43.8,90.5),box(43.8,71,50,90.5)]),PLL=uu([box(50.6,50.5,79.5,90.5),box(44.2,64.8,52,70.6),box(44.6,50.5,52,57.4)]),ADC=box(33.8,2.5,79.5,50),PW=box(122.4,28.5,154.6,72.4),RJ=box(122,2.,154.6,28),BT=box(82,77.5,128,91))
REG={k:v.difference(uu([Point(*q).buffer(3.4) for q in HOLES])).difference(RFL) for k,v in REG.items()}; NM=list(REG)
R_={}
def reg(k,s):
    for r in s.split(): R_[r]=k
reg('LN','C301 C302 C303 R301 U609 C670 C671 C672 C673 C674 R670 R671 R672 R673 R674')
reg('IF','C211 C212 C213 C3101 C3102 C3103 C3201 C3202 C3203 L3101 L3201 R3101 R3102 R3103 R3104 R3105 R3201 R3202 R3203 R3204 R3205 U303 C304 C305 C306')
reg('TX','C201 C202 C203 C206 C207 C208 C209 C210 C214 C215 C216 C217 C218 C219 C220 Q201 Q202 R205 R206 R207 R208 R209 R210 R211 U202 U203 U204 U205 U206 U604 C640 C641 C642 R640 R641')
reg('PLL','C101 C102 C103 C104 C105 C106 C107 C110 C111 C112 C113 C114 C115 C116 C117 C118 C119 C120 C121 C122 C123 C124 R101 R102 R103 R104 R105 R106 R107 R108 R109 R110 R111 R112 R113 R114 R115 R116 R117 R118 TP101 U102 U103 Y101 U605 C645 C646 C647 R645 R646 U606 C650 C651 C652 R650 R651')
reg('ADC','C401 C402 C403 C404 C405 C410 C411 C412 C413 C414 C415 C430 C431 C432 C433 C434 C435 C440 C441 C442 C443 C444 C445 C450 C451 C452 C453 C454 C460 C461 C462 L410 L411 L430 L431 R401 R402 R410 R411 R412 R413 R414 R415 R416 R430 R431 R432 R433 R434 R435 R436 U607 C655 C656 C657 U608 C660 C661 C662 C506 C507 C508')
reg('RJ','C501 C502 C503 C504 C505 R501'); reg('BT','C509 C510 C511 D501 D502 R502 R503 R504 R505')
reg('PW','C601 C610 C611 C612 C613 C614 C615 C620 C621 C622 C623 C624 C625 C630 C631 C632 C633 C634 C635 D601 F601 L610 L620 L630 R610 R611 R620 R621 R630 R631 U601 U602 U603')
REG['PLL']=REG['PLL'].difference(box(61.8,61.6,66.,65.4)); REG['ADC']=REG['ADC'].difference(uu([box(66.5,29.,69.5,39.),box(58,27.2,66,29),box(60,38.5,66,40.8)]))      # room to fan the pins out
miss=[r for r in C if r not in POS and r not in R_]; assert not miss,miss
nets=sorted({n for c in C.values() for n in c['nets'].values()}); NI={n:i for i,n in enumerate(nets)}; w={n:1. for n in nets}
for n in nets:
    if n.startswith('unconnected') or n=='GND': w[n]=0
for n in ('+3V3','+5V','+6V0','+12V','+3V3A','+1V8A','+5V_RF','+2V0','-4V5','+10V5','+5V5_PA'): w[n]=.12
for n in nets:
    if n.endswith(('SCL','SDA','LAT','SCK')): w[n]=.5
def padidx(r,p):
    ps=C[r]['pads']
    for i,q in enumerate(ps):
        if q[0]==p: return i
    for i,q in enumerate(ps):
        if C[r]['nets'].get(q[0],'').split('/')[-1]==p: return i
    raise KeyError((r,p))
PULL='''C110.1 U104.20 4;C111.1 U104.20 3;C112.1 U104.20 2;C113.1 U104.4 4;C114.1 U104.4 2;C115.1 U102.5 3;C116.1 U102.5 1.5;C117.1 U101.6 4;C118.1 U101.8 3;C119.1 U101.22 4;C120.1 U101.6 1;C121.1 Y101.4 3;C122.1 U101.18 4;C123.1 U101.19 4;C124.1 U101.18 1.5;C104.1 U102.4 2;C104.2 U102.1 2;C107.1 U104.22 4;R114.2 U101.5 3;C103.2 U101.4 3;C102.2 U101.5 3;R118.1 U102.1 1;
C201.1 U201.20 6;C202.1 U201.20 4;C203.1 U201.20 2.5;C208.1 U201.23 6;C209.1 U201.23 4;C210.1 U201.23 2;C211.1 U207.19 6;C212.1 U207.19 4;C213.1 U207.19 2;C214.1 U202.5 3;C215.1 U203.8 3;C216.1 U206.5 3;C217.1 U205.5 3;C218.1 U205.5 .5;C219.1 U205.5 1;C220.2 U205.2 3;R205.1 U206.7 1;R205.2 U206.8 1;
C301.1 U301.8 6;C302.1 U301.8 4;C303.1 U301.8 2;R301.2 U301.1 3;C304.1 U303.8 3;C305.1 U303.8 1.5;C306.2 U303.4 3;R3101.1 U302.4 2;C3101.1 U302.4 3;R3201.1 U302.6 2;C3201.1 U302.6 3;
C440.1 U402.49 3;C441.1 U402.53 3;C442.1 U402.59 3;C443.1 U402.63 3;C444.1 U402.50 2;C445.1 U402.53 1;C450.1 U402.10 3;C451.1 U402.19 3;C452.1 U402.28 3;C453.1 U402.37 3;C454.1 U402.28 1;C460.1 U401.3 3;C461.1 U401.9 3;C462.1 U401.3 1;C403.1 U402.55 2;C404.1 U402.55 3;C405.1 U402.57 2;C401.2 U402.1 3;C402.2 U402.2 3;R401.1 U402.24 3;C414.1 U402.51 1;C415.1 U402.52 1;C434.1 U402.62 1;C435.1 U402.61 1;
C506.1 J501.2 2;C507.1 J501.4 3;C508.1 J501.6 1.5;C509.1 J503.1 2;C510.1 J504.1 2;C511.1 J503.3 2;C655.1 U607.1 3;C656.1 U607.5 3;C657.1 U607.4 2;C660.1 U608.1 3;C661.1 U608.5 3;C662.1 U608.4 2;
C610.1 U601.3 4;C610.2 U601.4 3;C611.1 U601.3 5;C611.2 U601.4 4;C613.1 U601.6 3;C613.2 U601.5 3;L610.1 U601.5 4;C614.1 L610.2 3;C615.1 L610.2 2;C620.1 U602.3 4;C620.2 U602.4 3;C621.1 U602.3 5;C621.2 U602.4 4;C623.1 U602.6 3;C623.2 U602.5 3;L620.1 U602.5 4;C624.1 L620.2 3;C625.1 L620.2 2;C630.1 U603.3 4;C630.2 U603.4 3;C631.1 U603.3 5;C631.2 U603.4 4;C633.1 U603.6 3;C633.2 U603.5 3;L630.1 U603.5 4;C634.1 L630.2 3;C635.1 L630.2 2;C601.1 D601.1 2;F601.1 J601.1 2;D602.1 D601.1 1;
C640.1 U604.1 3;C642.1 U604.12 3;C645.1 U605.1 3;C647.1 U605.12 3;C650.1 U606.1 3;C652.1 U606.10 3;C670.1 U609.3 3;C673.1 U609.11 3;C674.1 U609.6 3;C671.1 U609.10 3;C671.2 U609.9 3;C672.1 U609.5 3;U604.12 R205.2 1;U606.10 U102.5 .6;U605.12 U104.20 .4'''
A=[]
for s in PULL.replace('\n','').split(';'):
    if s.strip(): a,b,ww=s.split(); a,b=a.split('.'),b.split('.'); A.append(((a[0],padidx(*a)),(b[0],padidx(*b)),float(ww)))
rp=lambda a,x,y:(x*np.cos(np.radians(a))+y*np.sin(np.radians(a)),-x*np.sin(np.radians(a))+y*np.cos(np.radians(a)))
def obox(r,x,y,a):
    b=C[r]['box']; q=[rp(a,u,v) for u in (b[0],b[2]) for v in (b[1],b[3])]; return box(x+min(u for u,_ in q),y+min(v for _,v in q),x+max(u for u,_ in q),y+max(v for _,v in q))
MOD=box(90.4,4,113,76)
def run(seed,N):
    refs=list(C); idx={r:i for i,r in enumerate(refs)}; g=.25; W,H=int(BW/g),int(BH/g); X,Y=np.meshgrid((np.arange(W)+.5)*g,(np.arange(H)+.5)*g); rng=np.random.default_rng(seed)
    mar=dict(LN=.35,IF=.3,TX=.35,PLL=.3,ADC=.3,PW=.35,RJ=.5,BT=.5); out=[f"{len(refs)} {len(nets)} {len(A)} {W} {H} {len(NM)+1}",' '.join(str(mar[k]) for k in NM)+' .1',' '.join(f'{w[n]:.3f}' for n in nets)]; LAND={}
    fx_=uu([obox(r,*POS[r]).buffer(.15,join_style=2) for r in POS])
    for r in refs:
        c=C[r]; b=c['box']; fixed=r in POS
        if not fixed: z=REG[R_[r]].bounds; x,y,ang=rng.uniform(z[0]+2,z[2]-2),rng.uniform(z[1]+2,z[3]-2),0; rg=NM.index(R_[r])
        else: x,y,ang=POS[r]; rg=len(NM)
        ps=[]
        for p in c['pads'][:210]:
            px,py=p[1],p[2]
            if fixed: px,py=rp(ang,px,py)
            ps.append((NI.get(c['nets'].get(p[0],''),-1),px,py))
        bx=list(b)
        if fixed: q=obox(r,0,0,ang).bounds; bx=list(q)
        out.append(f"{int(fixed)} {rg} {x:.4f} {y:.4f} 0 {bx[0]:.4f} {bx[1]:.4f} {bx[2]:.4f} {bx[3]:.4f} {len(ps)} "+' '.join(f'{a} {u:.4f} {v:.4f}' for a,u,v in ps))
    for a,b,ww in A: out.append(f'{idx[a[0]]} {a[1]} {idx[b[0]]} {b[1]} {ww}')
    for k in NM: out+=[''.join('0' if v else '1' for v in row) for row in contains_xy(REG[k].difference(fx_),X,Y)]
    out+=['0'*W]*H
    open(f'/tmp/sa{seed}.txt','w').write('\n'.join(out)); r=subprocess.run(['./anneal',f'/tmp/sa{seed}.txt',str(N),str(seed)],capture_output=True,text=True); R={}
    for l in r.stdout.splitlines(): i,x,y,ro,o,bl=l.split(); ref=refs[int(i)]; R[ref]=POS[ref] if ref in POS else (float(x),float(y),90*int(ro)); LAND[ref]=(float(o),float(bl))
    return r.stderr.strip(),R,LAND
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex: res=list(ex.map(lambda s:run(s,float(sys.argv[1])),range(int(sys.argv[2]))))
    for r in res: print(r[0])
    b=min(res,key=lambda r:(lambda q:float(q[1])+60*float(q[3])+120*float(q[5]))(r[0].split())); print('best',b[0],{k:v for k,v in b[2].items() if sum(v)>.05}); json.dump(b[1],open('/opt/k10/p/core/place.json','w'))
