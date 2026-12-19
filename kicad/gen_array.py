"""Array board and channel test board"""
import json,sys
from base import *
Rb='169'
# ------------------------------------------------------------ channel (used 16 times)
ch=B('Channel','channel.kicad_sch','One channel: three phase shifter bits','A4'); s=ch; y=70
s.hlabel((20,y+14),'RF_IN',180,'passive'); s.w((20,y+14),(55,y+14),(55,y+8)); s.sym(L_('TL_SHORT'),'TL1','λ/4, 90 Ω',34,y+22,270,fp='ppar:TL_BIAS',rp=(1.8,-.8),vp=(1.8,.8),just='(justify left)',bom=False); s.w((34,y+14),(34,y+19)); s.gnd((34,y+25))
for i,(t,x) in enumerate((('180',60),('90',118),('45',176))):
    p=s.sym(L_('PSBIT'),f'PS{i+1}',f'{t}° bit',x,y,fp='ppar:PS_'+t,rp=(-8,-1),vp=(-8,.8),just='(justify right)',bom=False)
    for j,(h,a) in enumerate((('A',5),('B',3))):
        yd=y+4 if h=='A' else y-4; d=s.sym(D('Device','D'),f'D{2*i+j+1}','MADP-000907-14020P',x+14,yd,270,fp='ppar:MADP-000907-14020',rp=(1.8,-.8),vp=(1.8,.8),just='(justify left)',props=dict(Datasheet='https://www.macom.com/products/product-detail/MADP-000907-14020P',Description='AlGaAs PIN diode, flip chip'))
        if h=='A': s.w(p.pin(5),(x+14,y+1)); s.w(p.pin(6),(x+12,y+3),(x+12,y+7),(x+14,y+7))
        else: s.w(p.pin(4),(x+14,y-1)); s.w(p.pin(3),(x+12,y-3),(x+12,y-7),(x+14,y-7))
        o=1 if h=='A' else -1; yr=y+o*12; s.w((x+5,y+o*8),(x+5,yr),(x+8,yr)); s.R(f'R{2*i+j+1}',Rb,x+11,yr,90,rp=(0,-3.3 if o<0 else 1.6),vp=(0,-2 if o<0 else 2.9)); s.w((x+14,yr),(x+30,yr))
    s.w((x+30,y-12),(x+30,y+26)); s.hlabel((x+30,y+26),f'C{t}',270,'input'); s.w((x+30,y+19),(x+24,y+19)); s.cg(f'C{i+1}','100p',(x+24,y+19),rp=(-1.8,-.8),vp=(-1.8,.8))
    xo=x-5
    if i<2: s.w((xo,y-8),(xo,y-17),(xo+42,y-17),(xo+42,y+14),(xo+58,y+14),(xo+58,y+8))
    else: s.w((xo,y-8),(xo,y-17),(xo+44,y-17)); s.hlabel((xo+44,y-17),'RF_OUT',0,'passive')
s.text(20,112,'Used 16 times on the array board and twice on the channel test board.\nReferences: hundreds digit = channel, last digits as here (channel 12: D1201 to D1206).\n\nControl line high (+3.3 V): about 20 mA for the pair, both diodes conduct.\nControl line low (-1.7 V): diodes blocked with 1.7 V reverse.\nAll diode currents return through the TL line, the shorted quarter-wave line.\nThe printed bits contain the hybrid, the load stubs and the bias chokes; dimensions in em/pb_*.json.',1.6)
def chpaths(root_paths,u,k): return (root_paths+'/'+u,lambda r:(re.sub(r'(\D+)(\d+)',lambda z:f'{z.group(1)}{100*k+int(z.group(2))}',r) if not r.startswith('#') else r[:4]+str(1000+100*k+int(r[4:]))))
CHP=[('RF_IN','l',4,'passive'),('C45','l',8,'input'),('C90','l',10,'input'),('C180','l',12,'input'),('RF_OUT','r',4,'passive')]
def build_array():
    # -------- driver (used 6 times)
    dr=B('Driver','driver.kicad_sch','Eight control lines','A4'); s=dr
    a=s.sym(D('74xx','74AHC595'),'U1','74AHC595',60,60,fp='Package_SO:TSSOP-16_4.4x5mm_P0.65mm',rp=(-6,-13),vp=(4,-13)); b=s.sym(D('74xx','74AHCT541'),'U2','74AC541',110,60,fp='Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm',rp=(-6,-15),vp=(3,-15))
    s.net(a,14,'SER',8,h='input'); s.net(a,11,'SCK',8,h='input'); s.net(a,12,'LAT',8,h='input'); s.net(a,10,'+3V3',4); s.net(a,13,'-1V7',4); s.net(a,9,'SOUT',8,h='output')
    for q_,(pa,pb,py) in enumerate(zip((15,1,2,3,4,5,6,7),range(2,10),range(18,10,-1))): s.net(a,pa,f'N{q_}',6); s.net(b,pb,f'N{q_}',6); s.net(b,py,f'Q{q_}',10,h='output')
    s.net(b,1,'-1V7',4); s.net(b,19,'-1V7',4)
    for i,k1,k2 in ((a,16,8),(b,20,10)): s.net(i,k1,'+3V3',2,d='u'); s.w(i.pin(k2),(i.pin(k2)[0],i.pin(k2)[1]+2)); s.pw((i.pin(k2)[0],i.pin(k2)[1]+2),'-1V7',180)
    for k,x in ((1,36),(2,50)): s.pw((x,92),'+3V3'); s.w((x,92),(x,94)); s.C(f'C{k}','100n' if k==1 else '1u',x,97); s.w((x,100),(x,102)); s.pw((x,102),'-1V7',180)
    s.text(20,116,'Both chips run from +3.3 V and -1.7 V. The shift register loads the next beam\nwhile the current one is in use; LAT switches all lines together.\nEach output of the 74AC541 drives two diodes with 10 mA each.',1.6)
    # -------- control and supply
    ct=B('Control','control.kicad_sch','Control input and negative supply','A4'); s=ct
    J=s.sym(D('Connector_Generic','Conn_02x07_Odd_Even'),'J2','To the core board',34,40,fp='Connector_PinHeader_1.27mm:PinHeader_2x07_P1.27mm_Vertical_SMD',rp=(0,-9),vp=(0,9.6),just='')
    for k,t in {1:'+3V3',3:'+3V3',5:'+3V3',7:'SER_3V',9:'SCK_3V',11:'LAT_3V',13:'SOUT_3V',2:'GND',4:'GND',6:'GND',8:'GND',10:'GND',12:'GND',14:'ID'}.items(): s.net(J,k,t,6,d='l' if k%2 else 'r')
    s.w((56,J.pin(14)[1]),(56,J.pin(14)[1])) ; s.R('R1','10k',60,60); s.w((60,57),(60,55)); s.label((60,55),'ID',90); s.gnd((60,63))
    u=s.U('ISO7741','U7',110,44,fp=L_('ISO7741').props['Footprint'])
    for k,t in {1:'+3V3',3:'SER_3V',4:'SCK_3V',5:'LAT_3V',6:'SOUT_3V',7:'+3V3',2:'GND',8:'GND',16:'+3V3',10:'+3V3',9:'-1V7',15:'-1V7'}.items(): s.net(u,k,t,8 if k in(3,4,5,6) else 4)
    for k,t,sh in ((14,'SER','output'),(13,'SCK','output'),(12,'LAT','output'),(11,'SOUT','input')): s.net(u,k,t,14,h=sh)
    v=s.sym(D('Regulator_SwitchedCapacitor','LM27762'),'U8','LM27762',110,106,fp='Package_SON:WSON-12-1EP_3x2mm_P0.5mm_EP1x2.65',rp=(-5,-8),vp=(1,-8)); q_=v.pin
    s.net(v,3,'+3V3',14); s.cg('C21','4.7u',(92,q_(3)[1]),'0603',rp=(-1.8,-.8),vp=(-1.8,.8)); s.net(v,8,'+3V3',6); s.net(v,12,'GND',6); s.noc(q_(1)); s.noc(q_(11)); s.net(v,2,'GND',4)
    s.w(q_(10),(98,q_(10)[1]),(98,q_(10)[1])); s.w((98,q_(10)[1]),(96,q_(10)[1]),(96,q_(10)[1]+ -0)); s.C('C22','1u',96,q_(10)[1]+3 if 0 else (q_(10)[1]+q_(9)[1])/2+0,0,rp=(-1.8,-.8),vp=(-1.8,.8)); ym=(q_(10)[1]+q_(9)[1])/2
    s.w((96,q_(10)[1]),(96,ym-3)); s.w((96,ym+3),(96,q_(9)[1]),q_(9)); s.w(q_(5),(124,q_(5)[1])); s.cg('C23','4.7u',(124,q_(5)[1]),'0603'); s.w(q_(4),(110,124),(112,124),q_(13)); s.gnd((110,124))
    yo=q_(6)[1]; yf=q_(7)[1]; s.w(q_(6),(160,yo)); s.w(q_(7),(132,yf)); s.R('R2','39k',136,yo-4 if 0 else (yo+yf)/2,0) if 0 else None
    s.w((132,yf),(132,yf-2)); s.R('R3','100k',132,yf-5,rp=(-1.8,-.8),vp=(-1.8,.8)); s.w((132,yf-8),(132,yf-9)); s.w((132,yf-9),(138,yf-9)); s.gnd((138,yf-9)); s.R('R2','39k',139,yf,90,rp=(0,-3.3),vp=(0,-2)); s.w((132,yf),(136,yf)); s.w((142,yf),(146,yf),(146,yo)); s.cg('C24','4.7u',(152,yo),'0603'); s.w((160,yo),(164,yo),(164,yo+2)); s.pw((164,yo+2),'-1V7',180)
    s.row(20,96,'C',[(25,'10u','0805'),(26,'10u','0805'),(27,'100n')],'+3V3'); s.flag((28,96)); s.gnd((12,108)); s.w((12,106),(12,108)); s.flag((12,106))
    s.text(12,114,'U21 moves the control signals from\n0/3.3 V to -1.7/3.3 V. SOUT returns the end\nof the shift chain, so the core board can\ncheck that every bit arrived.\nR21 identifies the board.\nU22 makes -1.7 V: 1.22 V x (1 + 39/100).\nIts positive output is not used.\nSupply: +3.3 V, up to 1 A.',1.6)
    # -------- root
    r=B('root','ppar_array.kicad_sch','OpenPPARadar array board','A2'); s=r
    s.text(16,12,'OpenPPARadar array board, revision C',3.2,True); s.text(16,18,'The same board transmits or receives. 16 columns at 6 mm, 3-bit phase shifters, 26 GHz.',1.8)
    J=s.sym(D('Connector','Conn_Coaxial'),'J1','2.92 mm',24,100,0,'y',fp='ppar:EL_2.92mm_Samtec_292',rp=(0,-5),vp=(0,-3.2),just=''); s.gnd(J.pin(2)); dv=s.U('DIV8','DIV1',46,100,'1:8 weighted',fp='ppar:DIV_1_8',bom=False); s.w(J.pin(1),dv.pin(1)); s.label((32,100),'RF')
    for i in range(8):
        y=dv.pin(2+i)[1]; w=s.sym(L_('WILK'),f'WD{i+1}','Wilkinson',66,y,fp='ppar:WILKINSON',rp=(0,-3.4),vp=(0,3.4),just='',bom=False); s.w(dv.pin(2+i),w.pin(1)); s.R(f'R{i+1}','100',78,y,0,'0201',rp=(1.6,-.8),vp=(1.6,.8))
        s.w(w.pin(2),(74,y-2),(74,y-3),(86,y-3)); s.w(w.pin(3),(74,y+2),(74,y+3),(86,y+3)); s.label((86,y-3),f'I{2*i+1}',180) ; s.label((86,y+3),f'I{2*i+2}',180)
    for k in range(16):
        x=110+(k//8)*88; y=24+(k%8)*24; p=s.sheet(ch,f'Channel {k+1}',x,y,24,15,CHP); s.w((x-10,p['RF_IN'][1]),p['RF_IN']); s.label((x-10,p['RF_IN'][1]),f'I{k+1}')
        for t in ('45','90','180'): q_=p['C'+t]; s.w((x-14,q_[1]),q_); s.label((x-14,q_[1]),f'B{k+1}_{t}')
        q_=p['RF_OUT']; an=s.sym(L_('ANTCOL'),f'ANT{k+1}','Column',x+38,q_[1],fp='ppar:ANT_COLUMN',bom=False); s.w(q_,an.pin(1)); s.label((x+26,q_[1]),f'A{k+1}')
    bits=[f'B{k+1}_{t}' for k in range(16) for t in ('180','90','45')]; bits=[bits[8*j+7-i] for j in range(6) for i in range(8)]; prev='SER'; dp=[]
    for j in range(6):
        x=286+(j//3)*52; y=24+(j%3)*34; nm=f'Driver {j+1}'; p=s.sheet(dr,nm,x,y,22,24,[('SER','l',4,'input'),('SCK','l',8,'input'),('LAT','l',12,'input'),('SOUT','l',20,'output')]+[(f'Q{i}','r',3+2.5*i if 0 else 3+2*i,'output') for i in range(8)]); dp.append(nm)
        nx=f'S{j+1}' if j<5 else 'SOUT'
        for t,n_ in (('SER',prev),('SCK','SCK'),('LAT','LAT'),('SOUT',nx)): q_=p[t]; s.w((x-8,q_[1]),q_); s.label((x-8,q_[1]),n_)
        prev=nx
        for i in range(8): q_=p[f'Q{i}']; s.w(q_,(x+32,q_[1])); s.label((x+32,q_[1]),bits[8*j+i],180)
    p=s.sheet(ct,'Control and supply',286,140,30,22,[('SER','r',5,'output'),('SCK','r',9,'output'),('LAT','r',13,'output'),('SOUT','r',17,'input')])
    for t in ('SER','SCK','LAT','SOUT'): q_=p[t]; s.w(q_,(326,q_[1])); s.label((326,q_[1]),t,180)
    s.text(286,172,'Each driver serves eight bits: 180, 90, 45 degrees of channel 1, then channel 2 and so on.\nWithin a driver, Q7 is the first of the eight and Q0 the last.\nDIV1 sets the weighting; WD1 to WD8 split equally and isolate neighbouring channels.\nDIV1, WD, TL, PS and ANT are printed copper; their shapes come from the field models.\nRF connector and PIN diode footprints follow with the layout.',1.8)
    r.paths=[('/'+r.id,lambda x:x)]; ch.paths=[];dr.paths=[]; pg=2
    for c_,nm,*_,u_ in r.sub:
        if c_ is ch: k=int(nm.split()[1]); ch.paths.append(chpaths('/'+r.id,u_,k))
        elif c_ is dr:
            k=int(nm.split()[1]); dr.paths.append(('/'+r.id+'/'+u_,(lambda k:lambda x:(re.sub(r'([A-Z]+)(\d+)',lambda z:f"{z.group(1)}{(2*(k-1) if z.group(1)=='U' else 2*(k-1)+30 if z.group(1)=='C' else 0)+int(z.group(2))}",x) if not x.startswith('#') else x[:4]+str(5000+100*k+int(x[4:]))))(k)))
        else: ct.paths=[('/'+r.id+'/'+u_,lambda x:{'U7':'U21','U8':'U22','R1':'R21','R2':'R22','R3':'R23'}.get(x,x))]
        ksch.PAGES[(c_.file,nm)]=str(pg); pg+=1
    write('array/','ppar_array',[r,ch,dr,ct],'')
def build_test():
    t=B('root','ppar_channel.kicad_sch','OpenPPARadar channel test board','A3'); s=t; s.text(16,12,'OpenPPARadar channel test board, revision C',3.2,True); s.text(16,18,'Measures one complete channel before the array board is built. Connector sites accept solderless 2.92 mm connectors, so two are enough.',1.8)
    n_=[0]
    def J(x,y,m=None,tx=None): n_[0]+=1; j=s.sym(D('Connector','Conn_Coaxial'),f'J{n_[0]}','Site, 2.92 mm',x,y,0,m,fp='ppar:EL_2.92mm_Samtec_292',rp=(0,-5),vp=(0,-3.2),just='',bom=False); s.gnd(j.pin(2)); return j.pin(1)
    for i,(y,tx) in enumerate(((44,'1  Channel, connector to connector'),(78,'2  Channel with its antenna column'))):
        s.text(16,y-13,tx,1.8,True); a=J(26,y,'y'); p=s.sheet(ch,f'Channel {i+1}',56,y-4,24,15,CHP); s.w(a,p['RF_IN'])
        for b in ('45','90','180'): q_=p['C'+b]; s.w((44,q_[1]),q_); s.label((44,q_[1]),'C'+b)
        if i==0: b=J(110,y); s.w(p['RF_OUT'],b)
        else: an=s.sym(L_('ANTCOL'),'ANT1','Column',110,y,fp='ppar:ANT_COLUMN',bom=False); s.w(p['RF_OUT'],an.pin(1))
    y=112; s.text(16,y-11,'3  Antenna column alone',1.8,True); a=J(26,y,'y'); an=s.sym(L_('ANTCOL'),'ANT2','Column',110,y,fp='ppar:ANT_COLUMN',bom=False); s.w(a,an.pin(1))
    for i,(y,tx,l) in enumerate(((134,'4  Calibration: through','20 mm'),(156,'5  Calibration: line, 90° longer','21.76 mm'))):
        s.text(16,y-10,tx,1.8,True); a=J(26,y,'y'); tl=s.sym(L_('TL_SHORT'),f'TL{i+1}',f'50 Ω, {l}',68,y,fp='ppar:TL_50_'+('20p0' if i==0 else '21p76'),rp=(0,-2.9),vp=(0,-1.5),bom=False,just=''); s.w(a,tl.pin(1)); b=J(110,y); s.w(tl.pin(2),b)
    y=178; s.text(16,y-10,'6  Calibration: open, half of the through line',1.8,True); a=J(26,y,'y'); s.w(a,(66,y)); s.noc((66,y)) if 0 else None; tl=s.sym(L_('TL_SHORT'),'TL3','50 Ω, 10 mm',68,y,fp='ppar:TL_50_10p0',rp=(0,-2.9),vp=(0,-1.5),bom=False,just=''); s.wires=[w for w in s.wires if w!=(a,(66,y))]; s.w(a,tl.pin(1)); s.noc(tl.pin(2))
    s.text(150,31,'Control and supply',1.8,True); c=s.sym(D('Connector_Generic','Conn_01x03'),'J20','Bench supply',160,44,0,'y',fp='Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',rp=(0,-5),vp=(0,5),just='')
    for k,r_ in ((1,'+3V3'),(2,'GND'),(3,'-1V7')): s.net(c,k,r_,6,d='r')
    for i,b in enumerate(('45','90','180')):
        y=70+i*20; c=s.sym(D('Connector_Generic','Conn_01x03'),f'JP{i+1}',f'{b}° bit',160,y,0,'y',fp='Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',rp=(0,-5),vp=(0,5),just='',bom=True); s.net(c,1,'+3V3',6,d='r'); s.net(c,2,'C'+b,18,d='r'); s.net(c,3,'-1V7',6,d='r')
    s.pw((200,44),'+3V3'); s.cg('C1','10u',(200,44),'0805'); s.w((200,44),(208,44)); s.flag((208,44)); s.cg('C2','100n',(208,44)); s.pw((226,60),'-1V7',180); s.w((226,60),(226,56)); s.C('C3','10u',220,53,0,'0805',rp=(-1.8,-.8),vp=(-1.8,.8)); s.w((220,56),(226,56)); s.w((220,50),(220,48)); s.flag((226,56)); s.gnd((232,50)); s.w((232,48),(232,50)); s.w((220,48),(232,48)); s.flag((232,48))
    s.text(150,128,'Each jumper sets one bit: position 1-2 conducts, 2-3 blocks. Leave none open.\n\nMeasure sites 4 to 6 first. They move the reference planes of the analyser to the board\n(through-reflect-line calibration), so connector losses drop out.\n\nThen record all eight states of site 1 from 24 to 28 GHz and compare them with em/channel.json.\nSite 2 in front of a small horn gives the radiated phase steps.',1.8)
    t.paths=[('/'+t.id,lambda x:x)]; ch.paths=[]
    for i,(c_,nm,*_,u_) in enumerate(t.sub): ch.paths.append(chpaths('/'+t.id,u_,i+1)); ksch.PAGES[(c_.file,nm)]=str(2+i)
    write('channel/','ppar_channel',[t,ch],'')
if __name__=='__main__': build_array(); build_test(); print('done')
