"""footprint library ppar.pretty"""
import os,glob,re,geo as G
from shapely.geometry import box,Polygon,Point
OUT='ppar.pretty'; os.makedirs(OUT,exist_ok=True); [os.remove(f) for f in glob.glob(OUT+'/*')]
q=lambda s:'"'+str(s).replace('"','\\"')+'"'; n=lambda v:('%.4f'%v).rstrip('0').rstrip('.') or '0'; n=lambda v,_n=n:'0' if _n(v)=='-0' else _n(v)
def fp(name,body,desc,attr='smd',ties=None,ry=-2,courtyard=None,fab=None,model=None):
    b=f'(footprint {q(name)} (version 20241229) (generator "ppar_gen") (layer "F.Cu") (descr {q(desc)}) (property "Reference" "REF**" (at 0 {n(ry)} 0) (layer "{"F.Fab" if "exclude_from_bom" in attr else "F.SilkS"}") (effects (font (size 0.7 0.7) (thickness 0.1)))) (property "Value" {q(name)} (at 0 {n(-ry)} 0) (layer "F.Fab") (hide yes) (effects (font (size 0.6 0.6) (thickness 0.1)))) (attr {attr})'
    if ties: b+=' (net_tie_pad_groups '+' '.join(q(t) for t in ties)+')'
    L=lambda r,l,w:''.join(f'(fp_line (start {n(a)} {n(c)}) (end {n(d)} {n(e)}) (stroke (width {w}) (type solid)) (layer "{l}"))' for (a,c),(d,e) in zip(r[:-1],r[1:]))
    if courtyard: x0,y0,x1,y1=courtyard; b+=L([(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)],'F.CrtYd',.05)
    if fab: x0,y0,x1,y1=fab; b+=L([(x0+.3,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0+.3),(x0+.3,y0)],'F.Fab',.1)
    if model: b+=f'(model {q(model)} (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'
    open(f'{OUT}/{name}.kicad_mod','w').write(b+body+')')
def pp(num,p,L='"F.Cu"',extra=''):
    c=p.representative_point(); r=min(.1,max(.02,p.exterior.distance(c)*1.2)); pts=[(a-c.x,b-c.y) for a,b in list(p.exterior.coords)[:-1]]
    return f'(pad {q(num)} smd custom (at {n(c.x)} {n(c.y)}) (size {n(r)} {n(r)}) (layers {L}){extra} (options (clearance outline) (anchor rect)) (primitives (gr_poly (pts '+' '.join(f'(xy {n(a)} {n(b)})' for a,b in pts)+') (width 0) (fill yes))))'
def rp(num,x,y,w,h,L='"F.Cu" "F.Mask" "F.Paste"',sh='roundrect (roundrect_rratio 0.2)'):
    k=sh.split(' ',1); return f'(pad {q(num)} smd {k[0]} (at {n(x)} {n(y)}) (size {n(w)} {n(h)}) (layers {L})'+(' '+k[1] if len(k)>1 else '')+')'
def th(num,x,y,d,w,L='"*.Cu" "*.Mask"',unused=True): return f'(pad {q(num)} thru_hole circle (at {n(x)} {n(y)}) (size {n(w)} {n(w)}) (drill {n(d)}) (layers {L})'+(' (remove_unused_layers yes) (keep_end_layers yes)' if unused else ' (zone_connect 2)')+')'
npth=lambda x,y,d:f'(pad "" np_thru_hole circle (at {n(x)} {n(y)}) (size {n(d)} {n(d)}) (drill {n(d)}) (layers "*.Cu" "*.Mask"))'
def keep(poly,layers,name):
    return f'(zone (net 0) (net_name "") (layers {" ".join(q(l) for l in layers)}) (name {q(name)}) (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.1) (keepout (tracks allowed) (vias allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (placement (enabled no) (sheetname "")) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5)) (polygon (pts '+' '.join(f'(xy {n(a)} {n(b)})' for a,b in list(poly.exterior.coords)[:-1])+')))'
RFA='exclude_from_pos_files exclude_from_bom allow_soldermask_bridges'
# printed parts
for i,t in enumerate(('180','90','45')):
    b=G.BITS[i]; fp('PS_'+t,''.join(pp(k,p) for k,v in b['pads'].items() for p in v),f'{t} degree phase shifter bit, copper as simulated. Origin: lower load line on the channel axis',RFA,b['ties'])
b=G.TLB; fp('TL_BIAS',''.join(pp('1',p) for p in b['pads']['1'])+pp('2',b['end'])+th('2',*b['via'],.25,.5),'Channel input with shorted quarter-wave line, 90 ohm: DC return of all diodes',RFA,b['ties'])
A=G.ANT; fp('ANT_COLUMN',th('1',0,0,.30,.50)+pp('1',A['feed'])+''.join(pp('1',p,'"B.Cu"') for p in G.noholes(A['patch']))+keep(Point(0,0).buffer(A['ap'][1],16),['In1.Cu'],'PIN_L5')+keep(Point(0,0).buffer(A['ap'][0],16),['In4.Cu'],'PIN_L2')+keep(box(*A['cav']),['In2.Cu','In3.Cu'],'PIN_CAVITY'),'Column of seven patches on the antenna side, with feed pin and matching line. Origin: feed pin',RFA)
fp('ANT_DUMMY',''.join(pp('',p,'"B.Cu"') for p in G.noholes(A['patch'])),'Unconnected antenna column for equal surroundings',RFA+' board_only')
b=G.DIV; fp('DIV_1_8',''.join(pp(k,p) for k,v in b['pads'].items() for p in v),'Weighted 1:8 divider, copper as simulated. Origin: input',RFA,b['ties'])
b=G.WK; fp('WILKINSON',''.join(pp(k,p) for k,v in b['pads'].items() for p in v),'Equal divider for a 0201 resistor, copper as simulated. Origin: input',RFA,b['ties'])
for L in (20.,21.76,10.): fp('TL_50_%s'%str(L).replace('.','p'),pp('1',box(-.207,-L/2+.06,.207,0))+pp('2',box(-.207,0,.207,L/2-.06)),f'50 ohm line, {L} mm, calibration standard',RFA,['1, 2'])
# PIN diode: chip 0.76 x 0.39, pads 0.18 long, 0.47 apart (data sheet V7). 1 = cathode
fp('MADP-000907-14020',rp('1',-.235,0,.22,.24,'"F.Cu" "F.Mask" "F.Paste"','rect')+rp('2',.235,0,.22,.24,'"F.Cu" "F.Mask" "F.Paste"','rect'),'MACOM AlGaAs PIN diode, flip chip 0.76 x 0.39 mm. Pin 1: cathode',courtyard=(-.48,-.3,.48,.3),fab=(-.38,-.195,.38,.195),ry=-.8,model='${KIPRJMOD}/ppar.3dshapes/madp.wrl')
# ceramic packages, estimated from the body size and 0.5 mm pitch
def lcc(name,nside,body,ep,pl,desc):
    s='' ; k=1; P=.5; o=body/2-pl/2+.15; w=.28
    for side in range(4):
        for i in range(nside):
            t=(i-(nside-1)/2)*P; x,y,a,b={0:(-o,t,pl,w),1:(t,o,w,pl),2:(o,-t,pl,w),3:(-t,-o,w,pl)}[side]; s+=rp(k,x,y,a,b); k+=1
    s+=rp(k,0,0,ep,ep,'"F.Cu" "F.Mask"','rect'); m=2 if ep<2 else 3; g=ep/m
    for i in range(m):
        for j in range(m): x,y=(i-(m-1)/2)*g,(j-(m-1)/2)*g; s+=f'(pad "" smd rect (at {n(x)} {n(y)}) (size {n(g*.75)} {n(g*.75)}) (layers "F.Paste"))'
    h=body/2+.4; fp(name,s,desc,courtyard=(-h,-h,h,h),fab=(-body/2,-body/2,body/2,body/2),ry=-h-.6,model='${KIPRJMOD}/ppar.3dshapes/lcc%d.wrl'%round(body))
lcc('LCC-24-1EP_4x4mm_ESTIMATED',6,4.,2.5,.60,'24-lead ceramic package 4x4 mm (LC4). Land pattern estimated, check against the data sheet'); lcc('LCC-12-1EP_3x3mm_ESTIMATED',3,3.,1.5,.55,'12-lead ceramic package 3x3 mm (LC3B). Land pattern estimated, check against the data sheet')
# solderless end launch. Origin: board edge, board towards -y
s=pp('1',box(-.207,-2.2,.207,-.05),'"F.Cu" "F.Mask"')
for x in (-3.24,3.24): s+=th('2',x,-2.79,2.06,3.4,unused=False)
fp('EL_2.92mm_Samtec_292',s,'Solderless 2.92 mm end launch, Samtec 292-J-P-EP-ST-EL-01. Holes 2.06 mm, 6.48 mm apart, 2.79 mm from the edge; check against the drawing','through_hole',courtyard=(-5.3,-5.3,5.3,0),ry=-6.2,model='${KIPRJMOD}/ppar.3dshapes/el292.wrl')
# 200-pin socket
s=''.join(rp(i+1,-4.1 if i%2==0 else 4.1,-31.65+.3*i,2.,.35,sh='rect') for i in range(200))+npth(0,33.4,1.1)+npth(0,-33.4,1.6)+''.join(f'(pad "MP" smd rect (at 12 {y}) (size 4.6 4.5) (layers "F.Cu" "F.Mask" "F.Paste"))' for y in (32.55,-32.55))
fp('SODIMM-200_Socket',s,'200-pin 0.6 mm DDR2 SO-DIMM socket, TE 1473005 style. Dimensions from a published footprint; check against the drawing',courtyard=(-5.6,-36,35.6,36),fab=(-4.6,-35.4,25.2,35.4),ry=-37,model='${KIPRJMOD}/ppar.3dshapes/sodimm.wrl')
# ---- simple bodies for the pictures (VRML, 0.1 inch units)
os.makedirs('ppar.3dshapes',exist_ok=True); U=1/2.54
def wrl(fn,B):
    o='#VRML V2.0 utf8\n'
    for x0,y0,z0,x1,y1,z1,c in B:          # KiCad footprint axes, y down -> VRML y up
        o+=f'Transform {{ translation {(x0+x1)/2*U:.4f} {-(y0+y1)/2*U:.4f} {(z0+z1)/2*U:.4f} children Shape {{ appearance Appearance {{ material Material {{ diffuseColor {c} specularColor 0.2 0.2 0.2 shininess 0.3 }} }} geometry Box {{ size {(x1-x0)*U:.4f} {(y1-y0)*U:.4f} {(z1-z0)*U:.4f} }} }} }}\n'
    open('ppar.3dshapes/'+fn,'w').write(o)
K='0.08 0.08 0.09'; GO='0.85 0.68 0.25'; ST='0.45 0.45 0.48'; GR='0.1 0.35 0.2'; W='0.7 0.7 0.66'
wrl('madp.wrl',[(-.38,-.195,.02,.38,.195,.2,'0.35 0.35 0.4')]); 
for b in (3,4): wrl(f'lcc{b}.wrl',[(-b/2,-b/2,.02,b/2,b/2,.9,W),(-b/2+.3,-b/2+.3,.9,b/2-.3,b/2-.3,1.1,GO)])
wrl('el292.wrl',[(-5.2,-5.2,.05,5.2,.0,3.2,ST),(-5.2,0,-4.2,5.2,4.5,3.2,ST),(-3.2,4.5,-3.2,3.2,11,3.2,GO),(-.1,-1.6,.03,.1,0,.23,GO)])
wrl('sodimm.wrl',[(-4.6,-35.4,.05,4.6,35.4,5.0,K),(4.6,-35.4,.05,25.2,-33.9,4.2,K),(4.6,33.9,.05,25.2,35.4,4.2,K),(3.0,-34,3.2,35.,34,4.2,GR),(12,-9,4.2,27,9,5.6,K),(14,14,4.2,25,24,5.4,K),(14,-26,4.2,25,-16,5.4,K)])
print(len(os.listdir(OUT)),'footprints')
