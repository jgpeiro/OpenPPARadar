import sys; sys.path.insert(0,'.'); from lib import *
import json
# ---- block diagram
s=S(700,452,'System block diagram')
s.rect(4,18,692,232,'none','#cfcfcf',1,4); s.text(12,34,'Transmit path',11,SUB,'start')
def arr(y,name,c,flip):
    s.rect(474,y,168,150,'#fff',INK,1.2,4,dash='5 3'); s.text(558,y+144,name,10.5,SUB)
y=40
s.box(16,y+42,80,42,'Reference',CT,'80 MHz'); s.box(118,y+42,84,42,'ADF4159',LO,'ramp + PLL'); s.box(224,y+42,84,42,'HMC739',LO,'26 GHz VCO'); s.box(330,y+42,54,42,'Split',LO,'2 ways'); s.box(404,y+42,58,42,'PA',RF,'+27 dBm')
for a,b in ((96,118),(202,224),(308,330),(384,404)): s.arrow((a,y+63),(b,y+63),st=LO if a<384 else RF)
s.arrow((266,y+42),(266,y+20),(160,y+20),(160,y+42),st=LO); s.text(213,y+15,'÷ 16 output',10.2,SUB)
def board(x,y,lab,tx):
    s.rect(x,y,222,118,'#fff',INK,1.1,4,dash='5 3'); s.text(x+111,y+110,lab,10.5,INK,w=600)
    a=(x+10,y+30,52,50); s.box(*a,'1:16',RF,'divider' if tx else 'combiner'); s.box(x+80,y+30,62,50,'16 × 3 bit',RF,'PIN diodes'); s.box(x+160,y+30,52,50,'16',RF,'columns')
    for p,q in ((x+62,x+80),(x+142,x+160)):
        for d in (-12,0,12): s.arrow((p,y+55+d),(q,y+55+d),st=RF,sw=1.1) if tx else s.arrow((q,y+55+d),(p,y+55+d),st=RF,sw=1.1)
    return x+10,y+55
a=board(472,y+6,'Array board, transmit',1); s.arrow((462,y+63),(482,y+63),st=RF)
s.text(583,y+24,'the same board, built twice',10.2,SUB)
y2=270
s.rect(4,y2-8,692,174,'none','#cfcfcf',1,4); s.text(134,y2+8,'Receive path',11,SUB,'start')
b=board(472,y2+10,'Array board, receive',0)
s.box(396,y2+44,60,42,'LNA',RF,'ADL8142'); s.box(312,y2+44,66,42,'I/Q mixer',LO,'HMC524A'); s.box(226,y2+44,68,42,'IF amp',IF,'filter'); s.box(140,y2+44,68,42,'ADC',IF,'2 × 14 bit'); s.box(16,y2+34,104,62,'FPGA',CT,'ECP5: timing,\nbeams, Ethernet')
s.arrow((482,y2+65),(456,y2+65),st=RF); s.arrow((396,y2+65),(378,y2+65),st=RF)
for p,q in ((312,294),(226,208),(140,120)):
    for d in (-6,6): s.arrow((p,y2+65+d),(q,y2+65+d),st=IF,sw=1.1)
s.arrow((357,124),(357,178),st=LO); s.box(322,178,70,34,'LO driver',LO,'HMC383'); s.line((357,212),(357,262),(345,262),st=LO,sw=1.4); s.arrow((345,262),(345,y2+44),st=LO)
s.line((44,y2+34),(44,226),st=DC,sw=1.3); s.line((44,226),(583,226),st=DC,sw=1.3); s.arrow((583,226),(583,y+124),st=DC); s.arrow((583,226),(583,y2+10),st=DC); s.text(470,221,'beam codes, 48 bits per board',10.2,SUB)
s.arrow((82,y2+34),(82,200),(160,200),(160,y+84),st=DC); s.text(125,195,'start of sweep',10.2,SUB)
s.box(16,y2+124,104,34,'PC',CT,'FFTs, detection'); s.arrow((68,y2+96),(68,y2+124),st=IF); s.text(76,y2+114,'Gigabit Ethernet',10.2,SUB,'start')
s.save('p01_block')
# ---- arrangement: front and side
s=S(700,330,'Mechanical arrangement'); k=1.575
s.text(120,16,'Front view',11.5,INK,w=600); X0,Y0=12,26; W,H=124*k,80*k
def front(y,lab):
    s.rect(X0,y,W,H,'#f4f1e6',INK,1.2,3)
    for i in range(18):
        x=X0+(11+i*6)*k; 
        for j in range(7): s.rect(x-1.7*k,y+(3.5+j*6.72)*k,3.4*k,2.7*k,T['cu'] if 0<i<17 else '#ddd','#b06a35' if 0<i<17 else '#aaa',.7)
        s.line((x,y+4*k),(x,y+(4+6*6.72+2)*k),st='#b06a35' if 0<i<17 else '#aaa',sw=.8)
    s.rect(X0+5*k,y+55*k,W-10*k,20*k,'#ebe7d8','#cfc9b4',1,2); s.text(X0+W/2,y+67*k,lab,10.5)
front(Y0,'transmit array'); front(Y0+H+26,'receive array, the same board')
s.dim(X0+W+12,Y0,X0+W+12,Y0+H,'80 mm',tp=(X0+W+26,Y0+H/2),rot=90); s.dim(X0,Y0+H*2+36,X0+W,Y0+H*2+36,'124 mm',tp=(X0+W/2,Y0+H*2+50)); s.dim(X0+W+12,Y0+H*.34,X0+W+12,Y0+H*.34,'') if 0 else None
s.text(X0+W/2,Y0+H+17,'absorber strip between the arrays',10.2,SUB)
x=340; s.text(x+38,12,'Side view',11.5,INK,w=600)
for yy in (Y0,Y0+H+26):
    s.rect(x,yy,5,H,T['sub'],INK,1); s.rect(x+5,yy+6,16,H-12,T['al'],LINE,1,2)
    for r in (.2,.35,.5): pass
s.rect(x-4,Y0+H+6,9,14,'#555','#333',1); s.rect(x+46,Y0+60,8,H*2-92,T['fr'],INK,1.1); s.rect(x+54,Y0+80,16,46,T['al'],LINE,1,2); s.rect(x+54,Y0+146,12,60,'#ddd',LINE,1,2)
for yy in (Y0+96,Y0+H+26+60): s.line((x+21,yy),(x+46,yy),st=RF,sw=2)
s.rect(x-14,Y0-5,104,H*2+39,'none','#9a9a9a',1.2,5,dash='6 4')
L=[(Y0+14,'Array board, 6 layers','columns in front, RF circuits behind',x+12),(Y0+74,'RF cover, one pocket per column','aluminium',x+18),(Y0+100,'Short coaxial cable, 2.92 mm','',x+34),(Y0+128,'Core board: synthesiser, PA, receiver','under its own cover',x+62),(Y0+186,'Digital section: ADC, FPGA, Ethernet','',x+60),(Y0+232,'Housing with thin plastic window','half a wave thick, about 3.5 mm at εr 2.7',x+88)]
for yy,t,u,xx in L: s.line((xx,yy),(462,yy),st=LINE,sw=.8); s.circ(xx,yy,1.8,INK,INK); s.text(468,yy+(0 if u else 4),t,11,INK,'start',w=600); u and s.text(468,yy+13,u,10.2,SUB,'start')
for a in (Y0+36,Y0+H+62): s.path(f'M{x-22} {a} q-8 14 0 28',st=RF,sw=1.3); s.path(f'M{x-30} {a-5} q-11 19 0 38',st=RF,sw=1.3)
s.save('p02_arr')
