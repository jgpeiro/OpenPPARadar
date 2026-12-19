from ksch import *; import ksch,re
PL='ppar.kicad_sym'; D=lambda a,b:lib(a,b); L_=lambda nm:lib('ppar',nm,PL)
CUST=('+5V5_PA','+5V_RF','+6V0','+10V5','-4V5','-1V7','+2V0','+3V3A','+1V8A','VGG'); RAIL=set(CUST)|{'+3V3','+12V','+5V','GND'}
SZ={'R':{'0201':'0201_0603','0402':'0402_1005','0603':'0603_1608','0805':'0805_2012','2512':'2512_6332'},'C':{'0201':'0201_0603','0402':'0402_1005','0603':'0603_1608','0805':'0805_2012','1206':'1206_3216','1210':'1210_3225'}}
class B(Sheet):
    c=0
    def R(s,ref,val,x,y,a=0,z='0402',**k): return s.sym(D('Device','R'),ref,val,x,y,a,fp=f"Resistor_SMD:R_{SZ['R'][z]}Metric",**k)
    def C(s,ref,val,x,y,a=0,z='0402',**k): return s.sym(D('Device','C'),ref,val,x,y,a,fp=f"Capacitor_SMD:C_{SZ['C'][z]}Metric",**k)
    def L(s,ref,val,x,y,a=0,fp='Inductor_SMD:L_0603_1608Metric',**k): return s.sym(D('Device','L'),ref,val,x,y,a,fp=fp,**k)
    def pw(s,p,name,a=0):
        B.c+=1; L=L_(name) if name in CUST else D('power',name); up=name!='GND'
        if a==0: vp=(0,-3.2) if up else (0,3.2); j=''
        else:
            left=(a==270)!=up; vp=(-2.9,0) if left else (2.9,0); j='(justify right)' if left else '(justify left)'
            if a==90: j='(justify left)' if left else '(justify right)'
        return s.sym(L,f'#PWR{B.c:03d}',name,p[0],p[1],a,vp=vp if a else vp,hide_val=name=='GND',just=j if a in(90,270) else '')
    def gnd(s,p,a=0): return s.pw(p,'GND',a)
    def flag(s,p): B.c+=1; return s.sym(D('power','PWR_FLAG'),f'#FLG{B.c:03d}','PWR_FLAG',p[0],p[1],0,vp=(0,-3.4),just='',hide_val=True)
    def cg(s,ref,val,p,z='0402',**k): c=s.C(ref,val,p[0],p[1]+3,0,z,**k); s.gnd((p[0],p[1]+6)); return c
    def U(s,name,ref,x,y,val=None,lb=None,fp=None,**k):
        L=D(*lb) if lb else L_(name); m=re.search(r'\(rectangle\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)',L.text)
        if m and 'rp' not in k: a,b,c_,d=[float(v)/G for v in m.groups()]; x0,y1=min(a,c_),max(b,d); k.update(rp=(x0-.4,-y1-.6),vp=(x0-.4,y1+.8),just='(justify right)')
        return s.sym(L,ref,val or name,x,y,fp=fp if fp is not None else L.props.get('Footprint',''),**k)
    def dirn(s,i,k):
        x,y,u,_,_=i.L.pins[str(k)]; P=[(a/G,b/G) for a,b,u_,*_ in i.L.pins.values() if u_ in(0,u)]; x/=G;y/=G; mx=max(abs(a) for a,_ in P); my=max(abs(b) for _,b in P)
        e={'l':x+mx,'r':mx-x,'u':my-y,'d':y+my}; 
        if abs(x)<mx-1e-6 and abs(y)<my-1e-6: return 'l' if x<0 else 'r'
        c=[q for q in e if abs(e[q])<1e-6]; return c[0] if len(c)==1 else (('l' if x<0 else 'r') if abs(x)>=abs(y)*.6 else ('u' if y>0 else 'd'))
    def net(s,i,k,t,n_=3,d=None,h=None):
        """short wire from pin k outwards, ending in a label, a hierarchical label (h=shape) or a power symbol"""
        p=i.pin(k); d=d or s.dirn(i,k); v={'l':(-1,0),'r':(1,0),'u':(0,-1),'d':(0,1)}[d]
        if t is None: s.noc(p); return
        e=(round(p[0]+v[0]*n_,3),round(p[1]+v[1]*n_,3)); s.w(p,e)
        if t in RAIL: s.pw(e,t,{'l':270 if t=='GND' else 90,'r':90 if t=='GND' else 270}.get(d,0) if d in 'lr' else (180 if d=='d' and t!='GND' else 0))
        elif h: s.hlabel(e,t,{'l':180,'r':0,'u':90,'d':270}[d],h)
        else: s.label(e,t,{'l':0,'r':180,'u':90,'d':270}[d])
    def nets(s,i,m,**k): 
        for a,b in m.items(): s.net(i,a,b,**k)
    def tp(s,ref,name,p): return s.sym(D('Connector','TestPoint'),ref,name,p[0],p[1],0,fp='TestPoint:TestPoint_Pad_D1.0mm',rp=(1.4,-2.6),vp=(1.4,-1.2),bom=False)
    def row(s,x,y,pre,items,rail,gap=8,z0='0402'):
        """row of capacitors from a rail to ground; items: (number, value, size)"""
        s.pw((x,y),rail); x0=x
        for n_,v,*z in items: s.cg(f'C{n_}',v,(x,y),z[0] if z else z0,rp=(1.5,-.9),vp=(1.5,.7)); xl=x; x+=gap
        if xl>x0: s.w((x0,y),(xl,y))
        return xl
    def ldo(s,x,y,ref,val,lb,vin,out,n_,fp='Package_TO_SOT_SMD:SOT-23-5',bp=True):
        i=s.sym(D(*lb),ref,val,x,y,fp=fp,rp=(-5,-5),vp=(0,-5)); q=i.pin; yy=q(1)[1]; s.pw((x-18,yy),vin); s.w((x-18,yy),q(1)); s.cg(f'C{n_}','1u',(x-14,yy),rp=(-1.8,-.8),vp=(-1.8,.8)); s.w(q(3),(x-10,q(3)[1]),(x-10,yy)); s.gnd(q(2))
        s.w(q(5),(x+24,yy)); s.cg(f'C{n_+1}','4.7u',(x+19,yy),'0603'); s.pw((x+24,yy),out)
        if bp: s.w(q(4),(x+10,q(4)[1]),(x+10,yy+3)); s.cg(f'C{n_+2}','10n',(x+10,yy+3))
        else: s.noc(q(4))
        return i
def write(OUT,PROJ,sheets,title):
    """sheets: list, root first; sheet.paths set by caller"""
    import os,json,shutil
    os.makedirs(OUT,exist_ok=True); fs=[x.file for x in sheets]
    for x in sheets:
        for ch,*_ in x.sub: pass
    for x in sheets:
        f0=x.file; x.file=OUT+f0; x.write(PROJ); x.file=f0
    shutil.copy('ppar.kicad_sym',OUT); open(OUT+'sym-lib-table','w').write('(sym_lib_table (version 7) (lib (name "ppar")(type "KiCad")(uri "${KIPRJMOD}/ppar.kicad_sym")(options "")(descr "OpenPPARadar symbols")))')
    shutil.rmtree(OUT+'ppar.pretty',ignore_errors=True); shutil.copytree('../pcb/ppar.pretty',OUT+'ppar.pretty'); shutil.rmtree(OUT+'ppar.3dshapes',ignore_errors=True); shutil.copytree('../pcb/ppar.3dshapes',OUT+'ppar.3dshapes'); open(OUT+'fp-lib-table','w').write('(fp_lib_table (version 7) (lib (name "ppar")(type "KiCad")(uri "${KIPRJMOD}/ppar.pretty")(options "")(descr "OpenPPARadar footprints")))')
    nc=lambda name,cl,tw,vd,vdr:dict(name=name,clearance=cl,track_width=tw,via_diameter=vd,via_drill=vdr,microvia_diameter=.3,microvia_drill=.1,diff_pair_gap=.2,diff_pair_via_gap=.25,diff_pair_width=.2,bus_width=12,wire_width=6,line_style=0,pcb_color='rgba(0, 0, 0, 0.000)',schematic_color='rgba(0, 0, 0, 0.000)')
    json.dump(dict(meta=dict(filename=PROJ+'.kicad_pro',version=3),net_settings=dict(meta=dict(version=4),classes=[nc('Default',.15,.15,.45,.25)],netclass_patterns=[])),open(OUT+PROJ+'.kicad_pro','w'),indent=1)
