"""Core board: sweep oscillator, transmitter, receiver, converter, FPGA module, power"""
from base import *
sh={}
def mk(n_,f,t,p='A3'): b=B(n_,f,t,p); sh[n_]=b; return b
# ============================================================ 1 oscillator
s=mk('osc','osc.kicad_sch','Sweep oscillator, 26 GHz')
y=s.U('XO_80MHz','Y101',30,88,'80 MHz'); s.net(y,1,'+3V3A',4); s.net(y,4,'+3V3A',2); s.net(y,2,'GND',1); s.R('R101','33',49,84,90); s.w(y.pin(3),(43,88)); s.w((43,88),(43,84),(46,84)); s.w((52,84),(57,84)); s.C('C101','1n',60,84,90); s.w((63,84),(72,84)); s.label((72,84),'REF',180); s.w((43,88),(43,94),(46,94)); s.R('R102','33',49,94,90); s.w((52,94),(60,94)); s.hlabel((60,94),'CLK80',0,'output')
u=s.U('ADF4159','U101',92,72); q_=u.pin
s.net(u,9,'REF',6)
for i,(k,t) in enumerate(((14,'PLL_CLK'),(15,'PLL_DATA'),(16,'PLL_LE'),(13,'PLL_CE'),(12,'PLL_TRIG'))):
    yy=112+i*8; s.hlabel((20,yy),t,180,'input'); s.w((20,yy),(26,yy)); s.R(f'R{103+i}','1k',29,yy,90); s.w((32,yy),(46,yy)); s.label((46,yy),t+'_1V8',180); s.net(u,k,t+'_1V8',12); s.R(f'R{108+i}','1.2k',52+i*8,118); s.w((52+i*8,115),(52+i*8,105)); s.label((52+i*8,105),t+'_1V8',270); s.gnd((52+i*8,121))
s.w(q_(23),(74,q_(23)[1]),(74,q_(23)[1]+2)); s.R('R113','5.1k',74,q_(23)[1]+5); s.gnd((74,q_(23)[1]+8))
for k in (6,7,8,22): pass
xa=[q_(k)[0] for k in (6,7,8,22)]; yt=q_(6)[1]
for k in (6,7,8,22): s.w(q_(k),(q_(k)[0],yt-3))
s.w((xa[0],yt-3),(xa[-1],yt-3)); s.pw((xa[0],yt-3),'+3V3A')
for k in (19,18): s.w(q_(k),(q_(k)[0],yt-3))
s.w((q_(19)[0],yt-3),(q_(18)[0],yt-3)); s.pw((q_(18)[0],yt-3),'+1V8A')
yb=q_(2)[1]; g=[q_(k)[0] for k in (2,3,25,1,10,11)]
for a in g: s.w((a,yb),(a,yb+2))
s.w((min(g),yb+2),(max(g),yb+2)); s.gnd((min(g),yb+2)); s.noc(q_(20)); s.noc(q_(21))
s.w(q_(17),(112,q_(17)[1]),(112,94),(118,94)); m=s.sym(D('74xGxx','74LVC1G34'),'U103','SN74LV1T34',130,94,fp='Package_TO_SOT_SMD:SOT-353_SC-70-5',rp=(4,4),vp=(4,5.6),just='(justify left)'); s.w((118,94),m.pin(2)); s.net(m,4,'PLL_MUX',10,h='output'); s.net(m,5,'+3V3',2); s.net(m,3,'GND',2)
# RF/16 input
yr=q_(5)[1]; s.w(q_(5),(64,yr)); s.C('C102','100p',61,yr,90); s.w((58,yr),(50,yr)); s.label((50,yr),'DIV16'); s.w((70,yr),(70,yr-5)); s.R('R114','49.9',70,yr-8); s.w((70,yr-11),(66,yr-11)); s.gnd((66,yr-11)); s.w(q_(4),(76,q_(4)[1])); s.w((76,q_(4)[1]),(52,q_(4)[1])); s.C('C103','100p',49,q_(4)[1],90,rp=(0,1.6),vp=(0,2.9)); s.w((46,q_(4)[1]),(43,q_(4)[1])); s.gnd((43,q_(4)[1]),270)
# loop filter
yc=q_(24)[1]; xo=150; s.w(q_(24),(140,yc)); o=s.U('AD8065','U102',xo,yc-2); 
s.w((140,yc),o.pin(4)); s.w((136,yc),(136,yc+12)); s.C('C104','120p',150,yc+12,90,rp=(0,2.4),vp=(0,3.7)); s.w((136,yc+12),(147,yc+12)); s.w((153,yc+12),(164,yc+12)); s.w((136,yc+12),(136,yc+21)); s.R('R115','1.2k',144,yc+21,90); s.C('C105','1.5n',154,yc+21,90,'0603'); s.w((136,yc+21),(141,yc+21)); s.w((147,yc+21),(151,yc+21)); s.w((157,yc+21),(164,yc+21),(164,yc-2)); s.w(o.pin(1),(168,yc-2))
s.w(o.pin(3),(138,o.pin(3)[1]),(138,40)); s.w((138,40),(128,40)); s.R('R116','10k',128,36); s.pw((128,33),'+3V3A'); s.w((128,39),(128,41)); s.R('R117','10k',128,44); s.gnd((128,47)); s.cg('C106','100n',(118,40)); s.w((118,40),(128,40))
s.net(o,5,'+10V5',2); s.net(o,2,'GND',2); s.R('R118','220',171,yc-2,90); s.w((174,yc-2),(192,yc-2)); s.cg('C107','100p',(180,yc-2)); s.tp('TP101','VTUNE',(186,yc-2))
v=s.U('HMC739LP4E','U104',205,yc+3); s.w((192,yc-2),v.pin(22)); 
for k in (20,4): s.w(v.pin(k),(v.pin(k)[0],v.pin(k)[1]-3))
s.w((v.pin(20)[0],v.pin(20)[1]-3),(v.pin(4)[0],v.pin(4)[1]-3)); s.pw((v.pin(20)[0],v.pin(20)[1]-3),'+5V_RF')
g=[v.pin(k)[0] for k in (25,11,15,17)]; yb=v.pin(25)[1]
for a in g: s.w((a,yb),(a,yb+2))
s.w((min(g),yb+2),(max(g),yb+2)); s.gnd((min(g),yb+2)); s.net(v,16,'RF_26G',16,h='output'); s.w(v.pin(10),(222,v.pin(10)[1])); s.w((222,v.pin(10)[1]),(236,v.pin(10)[1])); s.R('R119','49.9',236,v.pin(10)[1]+3,0,'0201'); s.gnd((236,v.pin(10)[1]+6)); s.net(v,2,'DIV16',10)
s.row(160,112,'C',[(110,'100p'),(111,'1n'),(112,'4.7u','0603'),(113,'100p'),(114,'4.7u','0603')],'+5V_RF'); s.row(208,112,'C',[(115,'100n'),(116,'10u','0805')],'+10V5'); s.row(160,134,'C',[(117,'100p'),(118,'100n'),(119,'100n'),(120,'10u','0805'),(121,'100n')],'+3V3A'); s.row(208,134,'C',[(122,'100n'),(123,'100n'),(124,'1u')],'+1V8A')
s.text(150,156,'Phase comparison at 40 MHz (80 MHz / 2). N = 26 GHz / 16 / 40 MHz = 40.6; the chip needs at least 23.\nThe op amp inverts, so the phase detector polarity is set to negative.\nLoop bandwidth about 280 kHz, phase margin 57 degrees for 400 MHz/V.\nMatch the charge-pump current to the measured tuning slope: 2.5 mA at 400 MHz/V, 4.8 mA at 200 MHz/V.\nThe synthesiser inputs take 1.8 V only: R103 to R112 divide the 3.3 V signals.\nU104: pins not shown are not connected inside and go to ground.',1.6)
# ============================================================ 2 transmitter
s=mk('tx','tx.kicad_sch','Transmitter and mixer drive'); y=60
s.hlabel((20,y),'RF_26G',180,'input'); w=s.sym(L_('WILK'),'WD201','Wilkinson',32,y,fp='ppar:WILKINSON',rp=(0,-3.6),vp=(0,3.8),just='',bom=False); s.w((20,y),w.pin(1)); s.R('R201','100',44,y,0,'0201'); s.w(w.pin(2),(40,y-2),(40,y-3),(44,y-3)); s.w(w.pin(3),(40,y+2),(40,y+3),(44,y+3)); s.w((44,y-3),(50,y-3),(50,40),(56,40)); s.w((44,y+3),(50,y+3),(50,100),(84,100))
s.R('R202','0',64,40,90,'0201'); s.w((56,40),(61,40)); s.w((67,40),(84,40)); 
for r,x in (('R203',57),('R204',71)): s.w((x,40),(x,42)); s.R(r,'DNF',x,45,0,'0201',dnp=True); s.gnd((x,48))
pa=s.U('HMC863ALC4','U201',95,40); s.w((84,40),pa.pin(3)); s.gnd(pa.pin(25)); J=s.sym(D('Connector','Conn_Coaxial'),'J201','TX, 2.92 mm',124,40,fp='ppar:EL_2.92mm_Samtec_292',rp=(0,-5),vp=(0,-3.2),just=''); s.w(pa.pin(16),J.pin(1)); s.gnd(J.pin(2))
# drain
s.w(pa.pin(20),(pa.pin(20)[0],22),(146,22)); 
for i,(c,z) in enumerate((('100p','0402'),('100n','0402'),('4.7u','0603'))): s.cg(f'C{201+i}',c,(104+i*8,22),z)
f=s.sym(D('Transistor_FET','AO3401A'),'Q201','AO3401A',150,24,90,fp='Package_TO_SOT_SMD:SOT-23',rp=(0,-6),vp=(0,-4.4),just='')
s.w((154,22),(160,22)); s.flag((138,22)); s.R('R205','0.1 1%',163,22,90,'0805',rp=(0,-3.4),vp=(0,-2.1)); s.w((166,22),(174,22)); s.pw((174,22),'+5V5_PA'); s.w((158,22),(158,26)); s.label((158,26),'ISN',270); 
s.w((150,28),(150,32)); s.R('R206','10k',156,32,90,rp=(0,1.6),vp=(0,2.9)); s.w((150,32),(153,32)); s.w((159,32),(174,32),(174,22)); n2=s.sym(D('Transistor_FET','Q_NMOS_GSD'),'Q202','BSS138',148,40,fp='Package_TO_SOT_SMD:SOT-23',rp=(3,-1),vp=(3,.8),just='(justify left)'); s.w((150,32),(150,36)); s.gnd(n2.pin(2)); s.w(n2.pin(1),(137,40)); s.label((137,40),'PA_ON',0)
a=s.sym(D('74xGxx','74LVC1G11'),'U202','74LVC1G11',196,60,fp='Package_TO_SOT_SMD:SOT-363_SC-70-6',rp=(3,6),vp=(3,7.6),just='(justify left)'); s.net(a,6,'TX_EN',12,d='l',h='input'); s.net(a,1,'SCAN_OK',12,d='l'); s.net(a,3,'NEG_OK',12,d='l',h='input'); s.net(a,4,'PA_ON',10,d='r'); s.net(a,5,'+3V3',2); s.net(a,2,'GND',2)
s.w((187,64),(187,68)) if 0 else None
m=s.sym(D('74xGxx','74LVC1G123'),'U203','74LVC1G123',196,100,fp='Package_SO:TSSOP-8_3x3mm_P0.65mm',rp=(5,-8),vp=(5,-6.6),just='(justify left)',unit=1); s.net(m,5,'SCAN_OK',10); s.net(m,2,'LAT',12,d='l',h='input'); s.net(m,1,'GND',4,d='l'); s.net(m,3,'+3V3',3,d='d')
s.net(m,7,'WD_RC',10); s.net(m,6,'WD_C',10); s.pw((160,84),'+3V3'); s.w((160,84),(160,87)); s.R('R207','100k',160,90); s.w((160,93),(160,97)); s.w((160,95),(152,95)); s.label((152,95),'WD_RC'); s.C('C206','470n',160,100,0,'0603'); s.w((160,103),(160,105),(152,105)); s.label((152,105),'WD_C')
mp=s.sym(D('74xGxx','74LVC1G123'),'U203','74LVC1G123',222,100,fp='Package_SO:TSSOP-8_3x3mm_P0.65mm',unit=2,rp=(2,-2),vp=(2,-.4),just='(justify left)'); s.net(mp,8,'+3V3',2); s.net(mp,4,'GND',2)
s.label((216,26),'TX_EN_',90) if 0 else None
s.w((178,56),(178,52)); s.w((178,52),(176,52)); s.R('R211','2.2k',173,52,90); s.w((170,52),(167,52)); s.gnd((167,52),270)
# gate voltage
d=s.sym(D('Analog_DAC','MCP4725xxx-xCH'),'U204','MCP4725',30,140,fp='Package_TO_SOT_SMD:SOT-23-6',rp=(-5,-9),vp=(-5,-7.6),just='(justify left)') if 0 else s.sym(D('Analog_DAC','MCP4725xxx-xCH'),'U204','MCP4725',30,140,fp='Package_TO_SOT_SMD:SOT-23-6',rp=(-6.4,-5),vp=(-6.4,-3.6),just='(justify right)')
s.net(d,5,'SCL',7,h='input'); s.net(d,4,'SDA',7,h='bidirectional'); s.net(d,6,'GND',3); s.net(d,3,'+3V3',2); s.net(d,2,'GND',2); s.w(d.pin(1),(42,140)); s.R('R208','10k 0.1%',45,140,90); s.w((48,140),(66,140)); s.w((50,140),(50,143)); s.R('R209','10k 0.1%',50,146); s.w((50,149),(50,152)); s.pw((50,152),'-4V5',180); s.cg('C207','100n',(60,140),rp=(1.5,-.9),vp=(1.5,.7))
o=s.U('AD8065','U205',76,142); s.w((66,140),o.pin(3)); s.w(o.pin(4),(66,144),(66,150),(88,150),(88,142)); s.w(o.pin(1),(91,142)); s.R('R210','100',94,142,90); s.w((97,142),(124,142)); s.net(o,5,'+3V3A',2); s.net(o,2,'-4V5',2)
for i,(c,z) in enumerate((('100p','0402'),('100n','0402'),('4.7u','0603'))): s.cg(f'C{208+i}',c,(102+i*8,142),z)
s.pw((124,142),'VGG'); s.flag((121,142)); s.net(pa,23,'VGG',2)
ii=s.sym(D('Sensor_Energy','INA219BxD'),'U206','INA219BID',196,140,fp='Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',rp=(3,-9),vp=(3,-7.6),just='(justify left)')
s.net(ii,7,'ISN',8); s.net(ii,8,'+5V5_PA',3)
s.net(ii,3,'SDA',8,h='bidirectional'); s.net(ii,4,'SCL',8,h='input'); s.net(ii,1,'GND',3); s.net(ii,2,'+3V3',3); s.net(ii,5,'+3V3',2); s.net(ii,6,'GND',2)
# mixer drive
lo=s.U('HMC383LC4','U207',95,100); s.w((84,100),lo.pin(3)); s.net(lo,19,'+5V_RF',2); s.gnd(lo.pin(25)); s.net(lo,16,'LO_26G',14,h='output')
s.row(112,78,'C',[(211,'100p'),(212,'1n'),(213,'2.2u','0603')],'+5V_RF'); s.row(228,60,'C',[(214,'100n'),(215,'100n'),(216,'100n')],'+3V3',9); s.row(20,160,'C',[(217,'100n'),(218,'100n'),(219,'10u','0805')],'+3V3A'); s.pw((60,166),'-4V5',180); s.w((60,166),(60,164),(52,164)) ; s.C('C220','100n',52,161); s.w((52,158),(52,156)); s.gnd((56,158)); s.w((52,156),(56,156),(56,158))
s.text(110,160,'The amplifier runs only if three conditions hold: the FPGA allows it, the beam was switched within the last\n47 ms (U203), and the negative supply is present. If the scan stops, transmission stops, without software.\n\nGate voltage = (DAC voltage - 4.5 V) / 2: -2.25 V at code 0, about -0.75 V at 350 mA.\nThe FPGA writes code 0 before it allows transmission. R211 keeps the amplifier off until the FPGA is ready.\nU206 measures the drain current; the FPGA adjusts the DAC.\n\nR202 to R204 form a pad for lower power. As drawn: none. 10 dB: R202 = 71.5, R203 = R204 = 95.3 ohm.',1.6)
# ============================================================ 3 receiver
s=mk('rx','rx.kicad_sch','Receiver'); y=62
J=s.sym(D('Connector','Conn_Coaxial'),'J301','RX, 2.92 mm',20,y,0,'y',fp='ppar:EL_2.92mm_Samtec_292',rp=(0,-5),vp=(0,-3.2),just=''); s.gnd(J.pin(2)); a=s.U('ADL8142','U301',40,y); s.w(J.pin(1),a.pin(3)); s.net(a,8,'+2V0',6); s.w(a.pin(1),(a.pin(1)[0],a.pin(1)[1]-1)); s.w((a.pin(1)[0],a.pin(1)[1]-1),(22,a.pin(1)[1]-1)); s.R('R301','634',22,a.pin(1)[1]-5); s.w((22,a.pin(1)[1]-2),(22,a.pin(1)[1]-1)); s.w((22,a.pin(1)[1]-8),(22,a.pin(1)[1]-10)); s.pw((22,a.pin(1)[1]-10),'+2V0')
def gb(i,ks):
    g=[i.pin(k) for k in ks]; yb=g[0][1]+2
    for p in g: s.w(p,(p[0],yb))
    s.w((min(p[0] for p in g),yb),(max(p[0] for p in g),yb)); s.gnd((min(p[0] for p in g),yb))
gb(a,(9,2,4,5,7)); x=s.U('HMC524ALC3B','U302',68,y); s.w(a.pin(6),x.pin(2)); gb(x,(13,1,3,7,8,10)); s.w(x.pin(9),(68,y-14)); s.hlabel((68,y-14),'LO_26G',90,'input')
s.row(16,90,'C',[(301,'100p'),(302,'100n'),(303,'4.7u','0603')],'+2V0')
def ifch(k,x0,y,pin,unit,pp,pn,po,IN,IP,OP,ON,FBP,FBN,VO,DIS,lab):
    n_=lambda i:f'{k}{i:02d}'
    s.w(pin,(82,pin[1]),(82,y),(x0,y)); s.w((86,y),(86,y+2)); s.R('R'+n_(1),'1k',86,y+5); s.gnd((86,y+8)); s.w((98,y),(98,y+2)); s.C('C'+n_(1),'3.3p',98,y+5); s.w((98,y+8),(98,y+9)); s.R('R'+n_(2),'49.9',98,y+12); s.gnd((98,y+15))
    s.L('L'+n_(1),'82n',x0+3,y,90); s.w((x0+6,y),(x0+16,y)); s.cg('C'+n_(2),'22p',(x0+10,y)); s.C('C'+n_(3),'1.5n',x0+19,y,90,'0603'); s.w((x0+22,y),(x0+34,y)); s.w((x0+25,y),(x0+25,y+2)); s.R('R'+n_(3),'200',x0+25,y+5); s.gnd((x0+25,y+8))
    u=s.sym(D('Amplifier_Operational','ADA4898-2'),'U303','ADA4898-2',x0+40,y+2,unit=unit,fp='Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.81mm',rp=(1,-5),vp=(1,-3.6),just='(justify left)'); s.w(u.pin(pn),(x0+34,y+4),(x0+34,y+11)); s.w((x0+34,y+11),(x0+37,y+11)); s.R('R'+n_(5),'402',x0+40,y+11,90); s.w((x0+43,y+11),(x0+48,y+11),(x0+48,y+2)); s.R('R'+n_(4),'100',x0+34,y+16); s.w((x0+34,y+11),(x0+34,y+13)); s.gnd((x0+34,y+19))
    s.w(u.pin(po),(x0+64,y+2)); s.hlabel((x0+64,y+2),'IF_'+lab,0,'output')
    return u
u1=ifch(31,102,30,x.pin(4),1,3,2,1,*[None]*8,'I'); u2=ifch(32,102,86,x.pin(6),2,5,6,7,*[None]*8,'Q')
sp=s.sym(D('Amplifier_Operational','ADA4898-2'),'U303','ADA4898-2',226,24,unit=3,fp='Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.81mm',rp=(3,-1),vp=(3,.8),just='(justify left)'); s.net(sp,8,'+5V_RF',2); s.net(sp,4,'-4V5',2); s.w(sp.pin(9),(226,32)); s.w((224,32),(226,32))
s.row(208,60,'C',[(304,'100n'),(305,'10u','0805')],'+5V_RF'); s.pw((240,66),'-4V5',180); s.w((240,66),(240,64),(232,64)); s.C('C306','100n',232,61); s.w((232,58),(232,56),(236,56),(236,57)); s.gnd((236,57))
s.text(16,132,'The array board comes first, so its 5.8 dB of loss add directly to the noise figure. The LNA sets the rest: 1.8 dB.\n\nEach mixer output sees a 50 ohm trap for the leftover 26 GHz and 52 GHz products (3.3 pF, 49.9 ohm),\nthen 1.5 nF into 200 ohm: the first of two high-pass poles. They weaken near echoes and the direct leakage.\nU303: gain 5. Its noise of 0.9 nV per root hertz stays well below the receiver noise.\nThe mixer outputs must not carry more than 2 mA of direct current.',1.6)
def two(s,kind,ref,val,x,y,a,b,z='0402',fp=None):
    """horizontal part between two named nets"""
    if kind=='R': s.R(ref,val,x,y,90,z)
    elif kind=='C': s.C(ref,val,x,y,90,z)
    else: s.L(ref,val,x,y,90,**({'fp':fp} if fp else {}))
    for e,n_,d in ((x-3,a,-1),(x+3,b,1)):
        p=(e+d*(6 if n_ not in RAIL else 2),y); s.w((e,y),p)
        if n_ in RAIL: s.pw(p,n_,(270 if n_=='GND' else 90) if d<0 else (90 if n_=='GND' else 270))
        else: s.label(p,n_,0 if d<0 else 180)
# ============================================================ 4 converter
s=mk('adc','adc.kicad_sch','Converter, 2 x 14 bits, 40 MHz')
u=s.U('ADA4940-2','U401',78,52); q_=u.pin
for ch_,(m_,p_,vo,di,fp_,op,on,fn),y in (('I',(1,24,17,20,2,18,19,23),0),('Q',(7,6,11,14,8,12,13,5),0)):
    for k,t in ((m_,'M'),(p_,'P'),(fp_,'FBP'),(fn,'FBN'),(op,'OP'),(on,'ON')): s.net(u,k,f'{ch_}_{t}',8)
    s.net(u,vo,'VCM',8); s.net(u,di,'+3V3A',3)
g=[q_(k)[0] for k in (3,4,9,10)]; yt=q_(3)[1]-2
for k in (3,4,9,10): s.w(q_(k),(q_(k)[0],yt))
s.w((min(g),yt),(max(g),yt)); s.pw((min(g),yt),'+3V3A')
g=[q_(k)[0] for k in (21,22,15,16,25)]; yb=q_(21)[1]+2
for a in g: s.w((a,yb-2),(a,yb))
s.w((min(g),yb),(max(g),yb)); s.gnd((min(g),yb))
for j,ch_ in enumerate('IQ'):
    k=410+20*j; y=96+j*56; N=lambda t:f'{ch_}_{t}'
    s.hlabel((17,y),'IF_'+ch_,180,'input'); s.w((17,y),(19,y)); s.C(f'C{k}','1.5n',22,y,90,'0603'); s.w((25,y),(29,y)); s.R(f'R{k}','200',32,y,90); s.w((35,y),(44,y)); s.label((44,y),N('M'),180)
    s.gnd((14,y+10),270); s.w((14,y+10),(19,y+10)); s.C(f'C{k+1}','1.5n',22,y+10,90,'0603'); s.w((25,y+10),(29,y+10)); s.R(f'R{k+1}','200',32,y+10,90); s.w((35,y+10),(44,y+10)); s.label((44,y+10),N('P'),180)
    two(s,'R',f'R{k+2}','1k',60,y,N('M'),N('FBP')); two(s,'C',f'C{k+2}','12p',60,y+10,N('M'),N('FBP')); two(s,'R',f'R{k+3}','1k',60,y+20,N('P'),N('FBN')); two(s,'C',f'C{k+3}','12p',60,y+30,N('P'),N('FBN'))
    for i,(o,v) in enumerate((('OP','+'),('ON','-'))):
        yy=y+i*22; s.w((84,yy),(93,yy)); s.label((84,yy),N(o)); s.R(f'R{k+4+i}','33',96,yy,90); s.w((99,yy),(103,yy)); s.L(f'L{k+i}','680n',106,yy,90); s.w((109,yy),(128,yy)); s.cg(f'C{k+4+i}','330p',(114,yy)); s.label((128,yy),f'VIN{"AB"[j]}{v}',180)
    s.w((122,y),(122,y+8)); s.R(f'R{k+6}','1k',122,y+11); s.w((122,y+14),(122,y+22))
ad=s.U('AD9251','U402',210,84); q_=ad.pin
for k,t in {51:'VINA+',52:'VINA-',62:'VINB+',61:'VINB-',57:'VCM',55:'VREF',58:'RBIAS',1:'CLKP',2:'CLKN'}.items(): s.net(ad,k,t,9,d='l')
for k in (56,3,47,48): s.net(ad,k,'GND',3,d='l')
for k,t in ((46,'ADC_CS'),(45,'ADC_SCK'),(44,'ADC_SDIO')): s.net(ad,k,t,12,d='l',h='input' if k!=44 else 'bidirectional')
for k in (4,5,25,26): s.noc(q_(k))
A_=[27]+list(range(29,37))+list(range(38,43)); B_=list(range(6,10))+list(range(11,19))+[20,21]
for nm,P in (('A',A_),('B',B_)):
    for i,k in enumerate(P): s.net(ad,k,f'D{nm}{i}',12,d='r',h='output')
s.net(ad,43,'ORA',12,d='r',h='output'); s.net(ad,22,'ORB',12,d='r',h='output'); s.noc(q_(23)); s.w(q_(24),(230,q_(24)[1])); s.R('R401','33',233,q_(24)[1],90,rp=(0,1.6),vp=(0,2.9)); s.w((236,q_(24)[1]),(252,q_(24)[1])); s.hlabel((252,q_(24)[1]),'DCO',0,'output')
for ks,r in (((49,50,53,54,59,60,63,64),'+1V8A'),((10,19,28,37),'+3V3')):
    g=[q_(k)[0] for k in ks]; yt=q_(ks[0])[1]-2
    for a in g: s.w((a,yt+2),(a,yt))
    s.w((min(g),yt),(max(g),yt)); s.pw((min(g),yt),r)
s.gnd(q_(65))
s.hlabel((150,154),'CLK80',180,'input'); s.w((150,154),(155,154)); s.C('C401','100n',158,154,90); s.w((161,154),(172,154)); s.label((172,154),'CLKP',180); s.w((150,164),(155,164)); s.gnd((150,164),270); s.C('C402','100n',158,164,90); s.w((161,164),(172,164)); s.label((172,164),'CLKN',180)
for i,(nm,vals) in enumerate((('VREF',((403,'1u'),(404,'100n'))),('VCM',((405,'100n'),)))):
    xx=196+i*30; s.label((xx,154),nm,90) ; s.w((xx,154),(xx+8*(len(vals)-1),154)) ; [s.cg(f'C{a}',b,(xx+8*j_,154)) for j_,(a,b) in enumerate(vals)]
s.label((250,154),'RBIAS',90); s.R('R402','10k 1%',250,157); s.gnd((250,160))
s.row(150,182,'C',[(440+i,'100n') for i in range(5)]+[(445,'10u','0805')],'+1V8A',9); s.row(208,182,'C',[(450+i,'100n') for i in range(4)]+[(454,'10u','0805')],'+3V3',9); s.row(256,182,'C',[(460,'100n'),(461,'100n'),(462,'10u','0805')],'+3V3A',9)
s.text(14,206,'U401: gain 5, differential, with the second high-pass pole at its input. The filter cuts above 8.5 MHz.\nU402 divides the 80 MHz clock by 2 and samples at 40 MHz. The FPGA filters and keeps every second sample: 20 MHz.\nClock and sweep come from the same 80 MHz source, so every sweep is sampled at the same instants.\nKeep the data lines short; DCO gets a series resistor.',1.6)
# ============================================================ 5 digital
s=mk('dig','digital.kicad_sch','FPGA module, Ethernet, array connectors','A3')
import mklib; SOD=mklib.SOD; c=s.U('COLORLIGHT_i5','J501',90,120)
use={}; odd=[k for k in sorted(SOD) if k%2 and 57<=k<=155 and SOD[k] not in('GND','5V')]; ev=[k for k in sorted(SOD) if not k%2 and 42<=k<=156 and SOD[k] not in('GND','5V')]
# pin order follows the layout: the converter fans out to the left row without crossings
use.update(zip(odd,['ADC_CS','ADC_SCK','ADC_SDIO','ORA']+[f'DA{i}' for i in range(13,-1,-1)]+['DCO','ORB']+[f'DB{i}' for i in range(13,-1,-1)]+['PLL_CLK','PLL_DATA','PLL_LE','PLL_CE','PLL_TRIG','PLL_MUX','TX_EN','NEG_OK','SCL','SDA','LAT']))
use.update(zip(ev[::-1],['LED2','LED1','UART_RX','UART_TX','SOUT_RX','SER_RX','SOUT_TX','SER_TX','SCK']))
HO={'PLL_CLK','PLL_DATA','PLL_LE','PLL_CE','PLL_TRIG','TX_EN','SCL','LAT','ADC_CS','ADC_SCK'}; BI={'SDA','ADC_SDIO'}; LOC={'SCK','SER_TX','SOUT_TX','SER_RX','SOUT_RX','UART_TX','UART_RX','LED1','LED2'}
for k,v in SOD.items():
    if v in('GND','5V'): continue
    t=use.get(k); side='l' if k%2 else 'r'
    if v.startswith('ETH2'): s.net(c,k,v,9,d=side)
    elif t is None: s.noc(c.pin(k))
    elif t in LOC: s.net(c,k,t,12,d=side)
    else: s.net(c,k,t,12,d=side,h='output' if t in HO else 'bidirectional' if t in BI else 'input')
s.pw(c.pin(2),'+5V'); s.gnd(c.pin(1))
r=s.sym(D('Connector','RJ45_JK0654219'),'J502','JK0654219NL',190,44,fp='Connector_RJ:RJ45_Pulse_JK0654219NL_Horizontal',rp=(0,-26),vp=(0,-24.4) if 0 else (12,-26),just='')
for k,t in {11:'1P',10:'1N',4:'2P',5:'2N',3:'3P',2:'3N',8:'4P',9:'4N'}.items(): s.net(r,k,'ETH2_'+t,10,d='l')
for i,k in enumerate((12,6,1,7)): s.net(r,k,f'CT{i+1}',6,d='l'); xx=150+i*9; s.label((xx,80),f'CT{i+1}',90); s.cg(f'C{501+i}','100n',(xx,80))
for k in (13,14,15,16): s.noc(r.pin(k))
s.w(r.pin('SH'),(190,72)); s.w((190,72),(210,72)); s.R('R501','1M',200,76,0,'0603'); s.w((200,72),(200,73)); s.C('C505','1n 2kV',210,76,0,'1206'); s.w((210,72),(210,73)); s.gnd((200,79)); s.gnd((210,79))
for j,(nm,y) in enumerate((('TX',110),('RX',140))):
    h=s.sym(D('Connector_Generic','Conn_02x07_Odd_Even'),f'J{503+j}',f'To the {"transmit" if j==0 else "receive"} array',190,y,fp='Connector_PinHeader_1.27mm:PinHeader_2x07_P1.27mm_Vertical_SMD',rp=(0,-10),vp=(0,9.6),just='')
    for k,t in {1:'+3V3',3:'+3V3',5:'+3V3',7:'SER_'+nm,9:'SCK',11:'LAT',13:'SOUT_'+nm,2:'GND',4:'GND',6:'GND',8:'GND',10:'GND',12:'GND'}.items(): s.net(h,k,t,8 if t not in RAIL else (3 if t=='GND' else 10),d='l' if k%2 else 'r')
    s.noc(h.pin(14))
h=s.sym(D('Connector_Generic','Conn_01x03'),'J505','Serial port',240,110,fp='Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',rp=(0,-5),vp=(0,5),just=''); s.net(h,1,'UART_TX',8,d='l'); s.net(h,2,'UART_RX',8,d='l'); s.net(h,3,'GND',3,d='l')
for i,nm in enumerate(('LED1','LED2')): x=236+i*16; s.label((x,134),nm,90); s.w((x,134),(x,136)); s.R(f'R{502+i}','1k',x,139); s.sym(D('Device','LED'),f'D{501+i}','green' if i==0 else 'red, transmitting',x,146,90,fp='LED_SMD:LED_0603_1608Metric',rp=(2.2,-.8),vp=(2.2,.8),just='(justify right)'); s.w((x,142),(x,143)); s.gnd((x,149))
for i,nm in enumerate(('SCL','SDA')): x=236+i*12; s.pw((x,158),'+3V3'); s.R(f'R{504+i}','4.7k',x,161); s.w((x,164),(x,168)); s.label((x,168),nm,270)
s.row(150,176,'C',[(506,'10u','0805'),(507,'100n'),(508,'47u','1210')],'+5V'); s.row(182,176,'C',[(509,'10u','0805'),(510,'10u','0805'),(511,'100n')],'+3V3')
s.text(148,188,'J501 takes a Colorlight i5 module: ECP5 FPGA, memory and two Gigabit Ethernet transceivers.\nThe pin names are the FPGA balls from the open documentation of the module.\nIts inputs and outputs run at 3.3 V. Check the socket height and pin 1 against a real module before layout.\nJ503 and J504 carry up to 1 A each at 3.3 V.',1.6)
# ============================================================ 6 power
s=mk('pwr','power.kicad_sch','Power supply')
J=s.sym(D('Connector','Barrel_Jack_Switch'),'J601','12 V, 2 A',18,30,fp='Connector_BarrelJack:BarrelJack_Horizontal',rp=(0,-6),vp=(0,-4.6),just='')
s.w(J.pin(1),(28,28)); s.w(J.pin(2),(24,36)); s.gnd((24,36)); s.noc(J.pin(3)); s.sym(D('Device','Fuse'),'F601','2 A',31,28,90,fp='Fuse:Fuse_1206_3216Metric',rp=(0,-3.2),vp=(0,-1.9),just=''); s.w((34,28),(38,28)); s.sym(D('Device','D_Schottky'),'D601','SS34',41,28,180,fp='Diode_SMD:D_SMA',rp=(0,-3.4),vp=(0,-2.1),just=''); s.w((44,28),(70,28)); s.sym(D('Device','D_Zener'),'D602','SMF15A',50,33,270,fp='Diode_SMD:D_SMF',rp=(1.8,-.8),vp=(1.8,.8),just='(justify left)'); s.w((50,28),(50,30)); s.gnd((50,36)); s.cg('C601','22u 25V',(62,28),'1210'); s.pw((70,28),'+12V'); s.flag((56,28)); s.w((24,36),(24,36)); s.flag((28,38)) ; s.w((28,38),(24,38)); s.w((24,36),(24,38))
s.inst=[i_ for i_ in s.inst if not (i_.ref.startswith('#PWR') and (i_.x,i_.y)==(24,36))]; s.gnd((24,38))
def buck(x,y,ref,out,rt,k,amp):
    """TPS62933: 1.2 MHz with RT to ground"""
    u=s.sym(D('Regulator_Switching','TPS62933'),ref,'TPS62933DRL',x,y,fp='Package_TO_SOT_SMD:SOT-583-8',rp=(-4,-10.8),vp=(-4,-9.3),just='(justify left)'); q_=u.pin; yv=q_(3)[1]
    s.pw((x-26,yv),'+12V'); s.w((x-26,yv),q_(3)); s.cg(f'C{k}','10u 25V',(x-22,yv),'1206',rp=(1.5,-.9),vp=(1.5,.7)); s.cg(f'C{k+1}','100n',(x-12,yv),rp=(1.5,-.9),vp=(1.5,.7)); s.noc(q_(2)); s.w(q_(1),(x-8,q_(1)[1]),(x-8,q_(1)[1]+3)); s.gnd((x-8,q_(1)[1]+3)); s.w(q_(7),(x-14,q_(7)[1]),(x-14,q_(7)[1]+1)); s.C(f'C{k+2}','10n',x-14,q_(7)[1]+4,rp=(-1.8,-.8),vp=(-1.8,.8)); s.gnd((x-14,q_(7)[1]+7)); s.gnd(q_(4))
    ys=q_(5)[1]; s.w(q_(6),(x+10,yv)); s.C(f'C{k+3}','100n',x+10,yv+3,rp=(1.5,-.9),vp=(1.5,.7)); s.w(q_(5),(x+18,ys)); s.w((x+10,ys),(x+10,yv+6)); s.L(f'L{k}','3.3u, '+amp,x+21,ys,90,fp='Inductor_SMD:L_Coilcraft_XxL4030',rp=(0,-2.8),vp=(0,-1.5)); s.w((x+24,ys),(x+56,ys)); s.w((x+28,ys),(x+28,ys+2)); s.R(f'R{k}',rt,x+28,ys+5,rp=(1.5,-.8),vp=(1.5,.8)); s.w((x+28,ys+8),(x+28,ys+11)); s.R(f'R{k+1}','10k',x+28,ys+14,rp=(1.5,-.8),vp=(1.5,.8)); s.gnd((x+28,ys+17)); s.w((x+28,ys+9),(x+12,ys+9),(x+12,q_(8)[1]),q_(8))
    s.cg(f'C{k+4}','22u',(x+38,ys),'0805'); s.cg(f'C{k+5}','22u',(x+47,ys),'0805'); s.pw((x+56,ys),out); s.flag((x+52,ys))
buck(44,66,'U601','+6V0','64.9k',610,'2 A'); buck(44,104,'U602','+5V','52.3k',620,'2 A'); buck(44,142,'U603','+3V3','31.6k',630,'4 A')
def lt(x,y,ref,nm,vin,rset,out,k):
    u=s.sym(D('Regulator_Linear',nm),ref,nm,x,y,fp='Package_SO:MSOP-12-1EP_3x4.039mm_P0.65mm_EP1.651x2.845mm' if '3045' in nm else D('Regulator_Linear',nm).props.get('Footprint',''),rp=(-6,-5.2),vp=(-1,-5.2),just='(justify left)'); q_={v[3]:u.pin(kk) for kk,v in reversed(list(u.L.pins.items()))}; yv=q_['IN'][1]
    s.pw((x-24,yv),vin); s.w((x-24,yv),q_['IN']); s.cg(f'C{k}','4.7u 25V',(x-20,yv),'0805',rp=(1.5,-.9),vp=(1.5,.7)); s.w(q_['EN/UV'],(x-9,q_['EN/UV'][1]),(x-9,yv)); s.w(q_['ILIM'],(x-9.0,q_['ILIM'][1])); s.w((x-9,q_['ILIM'][1]),(x-10,q_['ILIM'][1]),(x-10,y+10)); s.R(f'R{k}','249',x-10,y+13); s.gnd((x-10,y+16)); s.w(q_['SET'],(x-8,y+8),(x-2,y+8)) if 0 else None
    s.w(q_['SET'],(q_['SET'][0],y+6),(x-4,y+6)) if 0 else s.net(u,next(kk for kk,v in u.L.pins.items() if v[3]=='SET'),f'SET{k}',8,d='l'); s.label((x+2,y+12),f'SET{k}',0) ; s.w((x+2,y+12),(x+19,y+12)); s.R(f'R{k+1}',rset,x+8,y+15); s.C(f'C{k+1}','4.7u',x+19,y+15,0,'0603'); s.gnd((x+8,y+18)); s.gnd((x+19,y+18))
    s.gnd(q_['GND']); s.w(q_['OUT'],(x+30,yv)); s.w(q_['OUTS'],(x+10,q_['OUTS'][1]),(x+10,yv)); s.noc(q_['PG']); s.w(q_['PGFB'],(x+12,q_['PGFB'][1])); s.net(u,next(kk for kk,v in u.L.pins.items() if v[3]=='PGFB'),vin,4,d='r') if 0 else (s.pw((x+12,q_['PGFB'][1]),vin,270)); s.cg(f'C{k+2}','10u',(x+24,yv),'0805'); s.pw((x+30,yv),out)
lt(150,40,'U604','LT3045xMSE','+6V0','54.9k','+5V5_PA',640); lt(150,78,'U605','LT3045xMSE','+6V0','49.9k','+5V_RF',645); lt(150,116,'U606','LT3042xMSE','+12V','105k','+10V5',650)
s.ldo(232,40,'U607','LP2985-3.3',('Regulator_Linear','LP2985-3.3'),'+5V','+3V3A',655); s.ldo(232,66,'U608','LP2985-1.8',('Regulator_Linear','LP2985-1.8'),'+3V3','+1V8A',660)
v=s.sym(D('Regulator_SwitchedCapacitor','LM27762'),'U609','LM27762',240,112,fp='Package_SON:WSON-12-1EP_3x2mm_P0.5mm_EP1x2.65_ThermalVias',rp=(-5,-8),vp=(1,-8),just='(justify left)'); q_=v.pin
s.net(v,3,'+5V',4); s.row(266,90,'C',[(670,'4.7u','0603')],'+5V'); s.net(v,8,'+5V',4); s.net(v,12,'+5V',4); s.net(v,1,'NEG_OK',16,h='output'); ym=(q_(10)[1]+q_(9)[1])/2; s.C('C671','1u',224,ym,rp=(-1.8,-.8),vp=(-1.8,.8)); s.w(q_(10),(224,q_(10)[1])); s.w((224,q_(10)[1]),(224,ym-3)); s.w((224,ym+3),(224,q_(9)[1]),q_(9)); s.w(q_(5),(256,q_(5)[1])); s.cg('C672','4.7u',(256,q_(5)[1]),'0603'); s.w(q_(4),(240,130),(242,130),q_(13)); s.gnd((240,130))
for k,t in ((2,'FBP'),(7,'FBN')): s.net(v,k,t,8)
s.w(q_(11),(290,q_(11)[1])); s.cg('C673','4.7u',(282,q_(11)[1]),'0603'); s.pw((290,q_(11)[1]),'+2V0'); s.w(q_(6),(290,q_(6)[1])); s.cg('C674','10u',(282,q_(6)[1]),'0805'); s.w((290,q_(6)[1]),(296,q_(6)[1]),(296,q_(6)[1]+2)); s.pw((296,q_(6)[1]+2),'-4V5',180)
two(s,'R','R670','66.5k',226,152,'+2V0','FBP'); two(s,'R','R671','100k',262,152,'FBP','GND'); two(s,'R','R672','267k',226,162,'-4V5','FBN'); two(s,'R','R673','100k',262,162,'FBN','GND'); two(s,'R','R674','10k',226,172,'+3V3','NEG_OK_') if 0 else None
s.pw((216,84),'+3V3'); s.R('R674','10k',216,87); s.w((216,84),(216,84)); s.w((216,90),(216,q_(1)[1])) 
s.text(110,150,'+6.0 V feeds the quiet regulators of the power amplifier (5.5 V) and oscillator (5.0 V).\n+5 V feeds the FPGA module and the small regulators.\n+3.3 V feeds the logic and both arrays, up to 2 A.\n+10.5 V supplies only the op amp that tunes the oscillator.\nU609 makes -4.5 V (gate bias, IF amplifier) and +2.0 V for the LNA.\nNEG_OK goes high when both are present.\nConverters run at 1.2 MHz; their ripple falls inside the received band,\nso the filters after them matter. See the test plan.',1.6)
# ============================================================ root
r=B('root','ppar_core.kicad_sch','OpenPPARadar core board','A3'); s=r
s.text(16,12,'OpenPPARadar core board, revision C',3.2,True); s.text(16,18,'Makes the 26 GHz sweep, drives the transmit array, receives from the receive array and sends samples over Ethernet.',1.8)
def put(k,nm,x,y,w_,left,right):
    h=max(len(left),len(right))*3+5; p=s.sheet(sh[k],nm,x,y,w_,h,[(a,'l',4+3*i,t) for i,(a,t) in enumerate(left)]+[(a,'r',4+3*i,t) for i,(a,t) in enumerate(right)])
    for a,_ in left: s.w((x-14,p[a][1]),p[a]); s.label((x-14,p[a][1]),a)
    for a,_ in right: s.w(p[a],(x+w_+14,p[a][1])); s.label((x+w_+14,p[a][1]),a,180)
I_,O_,BB_='input','output','bidirectional'
put('osc','1 Oscillator',44,36,34,[(a,I_) for a in ('PLL_CLK','PLL_DATA','PLL_LE','PLL_CE','PLL_TRIG')],[('RF_26G',O_),('CLK80',O_),('PLL_MUX',O_)])
put('tx','2 Transmitter',44,76,34,[('RF_26G',I_),('TX_EN',I_),('LAT',I_),('NEG_OK',I_),('SCL',I_),('SDA',BB_)],[('LO_26G',O_)])
put('rx','3 Receiver',44,118,34,[('LO_26G',I_)],[('IF_I',O_),('IF_Q',O_)])
put('adc','4 Converter',150,36,34,[('IF_I',I_),('IF_Q',I_),('CLK80',I_),('ADC_CS',I_),('ADC_SCK',I_),('ADC_SDIO',BB_)],[(f'DA{i}',O_) for i in range(14)]+[('ORA',O_),('DCO',O_)]+[(f'DB{i}',O_) for i in range(14)]+[('ORB',O_)])
put('dig','5 Digital',258,36,34,[(f'DA{i}',I_) for i in range(14)]+[('ORA',I_),('DCO',I_)]+[(f'DB{i}',I_) for i in range(14)]+[('ORB',I_),('PLL_MUX',I_),('NEG_OK',I_)],[(a,O_) for a in ('PLL_CLK','PLL_DATA','PLL_LE','PLL_CE','PLL_TRIG','TX_EN','LAT','SCL','ADC_CS','ADC_SCK')]+[('SDA',BB_),('ADC_SDIO',BB_)])
put('pwr','6 Power',44,146,34,[],[('NEG_OK',O_)])
s.text(30,172,'Supply rails\n\n+12V     input after fuse and diode\n+6V0     for the quiet regulators\n+5V      FPGA module\n+3V3     logic, converter outputs, both array boards\n+5V5_PA  power amplifier\n+5V_RF   oscillator, mixer driver, IF amplifier\n+3V3A, +1V8A   synthesiser, converter\n+2V0     low-noise amplifier\n+10V5    tuning op amp\n-4V5     gate bias, IF amplifier',1.6)
r.paths=[('/'+r.id,lambda x:x)]
for i,(c_,nm,*_,u_) in enumerate(r.sub): c_.paths=[('/'+r.id+'/'+u_,lambda x:x)]; ksch.PAGES[(c_.file,nm)]=str(i+2)
write('core/','ppar_core',[r]+list(sh.values()),'')
print('parts',sum(1 for x in [r]+list(sh.values()) for i in x.inst if not i.ref.startswith('#')))
