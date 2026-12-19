"""(KiCad Python) tracks, fences, stitching, zones, masks, text, references. argv: project, output name"""
import pcbnew,json,math,sys,os,collections; sys.path.insert(0,'/p'); import kfix,numpy as np; from pcbnew import VECTOR2I,FromMM,ToMM
from shapely.geometry import Polygon,Point,LineString,box; from shapely.ops import unary_union as uu; from shapely.strtree import STRtree
PR=sys.argv[1]; D=f'/tmp/ppar_{PR}'; os.chdir('/p/'+PR); B=json.load(open('bd.json')); O=json.load(open('copper.json')); TR=json.load(open('tracks.json')) if os.path.exists('tracks.json') else []; V=lambda x,y:VECTOR2I(FromMM(float(x)),FromMM(float(y))); NL=B['layers']
LY=[pcbnew.F_Cu]+[pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.In3_Cu,pcbnew.In4_Cu][:NL-2]+[pcbnew.B_Cu]; b=pcbnew.LoadBoard('stage1.kicad_pcb'); N={n.GetNetname():n for n in b.GetNetInfo().NetsByNetcode().values()}; X=lambda q:list(q.geoms) if hasattr(q,'geoms') else [q]
cop=[[] for _ in range(NL)]; hole=[]; BIG=[]
for o in O:
    for p in o['p']:
        if len(p)>2: cop[o['l']].append((Polygon(p).buffer(0),o['net']))
    if o['th'] and o['l']==0 and o['ref']!='via': BIG.extend([Polygon(p).buffer(0) for p in o['p']])
    if o['th'] and o['l']==0: hole.append((o['x'],o['y'],o['dr']/2))
def via(x,y,net,dr,di,keep=False):
    v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetDrill(FromMM(dr)); v.SetWidth(FromMM(di)); v.SetNet(N[net]); v.SetRemoveUnconnected(not keep); v.SetKeepStartEnd(False); b.Add(v)
VD=B.get('via',[.2,.45]); seen=[]
for r in TR:
    if r['t']=='t':
        for a,c in zip(r['p'][:-1],r['p'][1:]):
            t=pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(FromMM(r['w'])); t.SetLayer(LY[r['l']]); t.SetNet(N[r['net']]); b.Add(t)
        cop[r['l']].append((LineString(r['p']).buffer(r['w']/2),r['net']))
    else:
        tw=[(x,y) for x,y,n_ in seen if n_==r['net'] and math.hypot(r['x']-x,r['y']-y)<.42]
        if any(math.hypot(r['x']-x,r['y']-y)<.02 for x,y in tw): continue
        if tw:                                   # twin via of the same net: one hole, short copper in its place
            for l_ in {q['l'] for q in TR if q['t']=='t' and q['net']==r['net'] and any(math.hypot(u-r['x'],v-r['y'])<.02 for u,v in q['p'])}:
                t=pcbnew.PCB_TRACK(b); t.SetStart(V(r['x'],r['y'])); t.SetEnd(V(*tw[0])); t.SetWidth(FromMM(.3)); t.SetLayer(LY[l_]); t.SetNet(N[r['net']]); b.Add(t); cop[l_].append((LineString([(r['x'],r['y']),tw[0]]).buffer(.15),r['net']))
            continue
        seen.append((r['x'],r['y'],r['net'])); via(r['x'],r['y'],r['net'],*VD); hole.append((r['x'],r['y'],VD[0]/2)); [cop[l].append((Point(r['x'],r['y']).buffer(VD[1]/2),r['net'])) for l in range(NL)]
out=Polygon(B['outline'])
def outl(z,poly):
    o=z.Outline(); o.NewOutline(); [o.Append(V(x,y)) for x,y in list(poly.exterior.coords)[:-1]]
    for i in poly.interiors: h_=o.NewHole(); [o.Append(V(x,y),-1,h_) for x,y in list(i.coords)[:-1]]
for k in B['keep']:
    for q in X(Polygon(k['poly'][0],k['poly'][1:])):
        z=pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(k.get('tracks',False)); z.SetDoNotAllowVias(k.get('vias',False)); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetDoNotAllowZoneFills(True); ls=pcbnew.LSET(); [ls.AddLayer(LY[l]) for l in k['l']]; z.SetLayerSet(ls); z.SetZoneName(k['name']); outl(z,q); b.Add(z)
K0=uu([Polygon(k['poly'][0],k['poly'][1:]) for k in B['keep'] if 0 in k['l']]) if B['keep'] else Polygon()
for l,net,p,cl,prio,name in B['zones']:
    z=pcbnew.ZONE(b); z.SetLayer(LY[l]); z.SetNet(N[net]); z.SetLocalClearance(FromMM(cl)); z.SetMinThickness(FromMM(.15)); z.SetAssignedPriority(prio); z.SetZoneName(name); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(FromMM(.2)); z.SetThermalReliefSpokeWidth(FromMM(.25)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); outl(z,Polygon(p[0],p[1:]) if isinstance(p[0][0],list) else Polygon(p)); b.Add(z)
# a second (and third) hole beside every hole that carries supply current
tw_=set(B.get('twin',[])); nt2=0
if tw_:
    T0=[STRtree([p for p,_ in c]) for c in cop]; add=[[] for _ in range(NL)]; KR=K0.buffer(.1); SMA=[Polygon(p).buffer(0) for o in O if o['l']==0 and o['pad'] and not o['th'] for p in o['p'] if len(p)>2]; SMT=STRtree(SMA)
    for x,y,n in list(seen):
        if n not in tw_: continue
        ls=[l for l in range(NL) if any(q['t']=='t' and q['net']==n and q['l']==l and LineString(q['p']).distance(Point(x,y))<.02 for q in TR)]; got=0
        for r_ in (.5,.6,.7):
            for a in range(0,360,15):
                if got==2: break
                u,v=x+r_*math.cos(math.radians(a)),y+r_*math.sin(math.radians(a)); c=Point(u,v).buffer(.225+.14); s_=LineString([(x,y),(u,v)]).buffer(.225+.14)
                if not out.buffer(-.6).contains(c) or KR.intersects(c) or any(math.hypot(u-h[0],v-h[1])<.1+h[2]+.25 for h in hole): continue
                if any(SMA[k].intersects(Point(u,v).buffer(.26)) for k in SMT.query(c)): continue
                bad=False
                for l in range(NL):
                    g=uu([c,s_]) if l in ls else c
                    if any(cop[l][k][1]!=n and cop[l][k][0].intersects(g) for k in T0[l].query(g)) or any(m!=n and p.intersects(g) for p,m in add[l]): bad=True; break
                if bad: continue
                via(u,v,n,*VD); hole.append((u,v,VD[0]/2)); got+=1; nt2+=1
                for l in range(NL): add[l].append((Point(u,v).buffer(.225),n))
                for l in ls:
                    t=pcbnew.PCB_TRACK(b); t.SetStart(V(x,y)); t.SetEnd(V(u,v)); t.SetWidth(FromMM(.45)); t.SetLayer(LY[l]); t.SetNet(N[n]); b.Add(t); add[l].append((LineString([(x,y),(u,v)]).buffer(.225),n))
    for l in range(NL): cop[l]+=add[l]
    print('extra supply vias',nt2,'beside',sum(n in tw_ for *_,n in seen))
# ground vias
tr=[STRtree([p for p,_ in c]) for c in cop]; HG=collections.defaultdict(list)
for h in hole: HG[(int(h[0]),int(h[1]))].append(h)
SM=[Polygon(p).buffer(0) for o in O if o['l']==0 and o['pad'] and not o['th'] and o['ref'][:2] not in ('PS','TL','AN','DI','WD') for p in o['p'] if len(p)>2]; ST=STRtree(SM) if SM else None
edge=out.buffer(-.55); nov=uu([Polygon(p) for p in B.get('novia',[])]+[q.buffer(.32) for q in BIG]); gz={l:uu([Polygon(p[0],p[1:]) if isinstance(p[0][0],list) else Polygon(p) for ll,n,p,*_ in B['zones'] if ll==l and n=='GND']) for l in range(NL)}; placed=0
gl=[l for l in range(NL) if not gz[l].is_empty]
def free(x,y,dr,di,hh,cl=.155,pocket=True):
    c=Point(x,y)
    if not edge.contains(c) or nov.contains(c) or (pocket and K0.buffer(di/2-.02).contains(c)): return False
    for i in (-1,0,1):
        for j in (-1,0,1):
            for q in HG[(int(x)+i,int(y)+j)]:
                if math.hypot(x-q[0],y-q[1])<max(hh,dr/2+q[2]+.25): return False
    for q in hole:
        if q[2]>.4 and math.hypot(x-q[0],y-q[1])<dr/2+q[2]+.3: return False
    d=c.buffer(di/2+cl)
    for l in range(NL):
        for k in tr[l].query(d):
            if cop[l][k][1]!='GND' and cop[l][k][0].intersects(d): return False
    if ST is not None:
        e=c.buffer(di/2+.05)
        if any(SM[k].intersects(e) for k in ST.query(e)): return False
    return True
def put(x,y,dr,di):
    global placed; via(x,y,'GND',dr,di,True); HG[(int(x),int(y))].append((x,y,dr/2)); placed+=1
for f in B.get('fence',[]):
    L=LineString(f['p']); n=max(1,round(L.length/f['pitch']))
    for i in range(n+1):
        for o in (0,.1,-.1,.2,-.2,.3,-.3):
            q=L.interpolate(min(max(i*L.length/n+o,0),L.length))
            if free(q.x,q.y,f['dr'],f['di'],f.get('hh',.5),cl=f.get('cl',.155),pocket=False): put(q.x,q.y,f['dr'],f['di']); break
nf=placed; s=B.get('stitch',[1.8,.25,.5]); bb=out.bounds
for x in np.arange(bb[0]+1,bb[2],s[0]):
    for y in np.arange(bb[1]+1,bb[3],s[0]):
        if 0 in gl and free(x,y,s[1],s[2],1.1): put(x,y,s[1],s[2])
print('fence vias',nf,'stitching vias',placed-nf)
# solder mask openings live in one board-only footprint, because they cross nets on purpose
MF=pcbnew.FOOTPRINT(b); MF.SetReference('MASK1'); MF.SetAttributes(pcbnew.FP_SMD|pcbnew.FP_BOARD_ONLY|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES); MF.SetAllowSolderMaskBridges(True); MF.Reference().SetVisible(False); MF.Value().SetVisible(False); b.Add(MF)
def simple(poly):
    if not poly.interiors: return [poly] if poly.area>.004 else []
    x=poly.interiors[0].centroid.x; m=poly.bounds; o=[]
    for c in (box(m[0]-1,m[1]-1,x,m[3]+1),box(x,m[1]-1,m[2]+1,m[3]+1)):
        for k in X(poly.intersection(c)):
            if k.geom_type=='Polygon': o+=simple(k)
    return o
for side,p in B['mask']:
    q=Polygon(p[0],p[1:])
    if side=='F': 
        near=[k.buffer(.22,join_style=2) for k in SM if k.intersects(q) and k.area<6]; q=q.difference(uu(near)) if near else q
    for k in X(q.buffer(-.03).buffer(.03)):
        if k.geom_type!='Polygon': continue
        for m in simple(k):
            z=pcbnew.PCB_SHAPE(MF); z.SetShape(pcbnew.SHAPE_T_POLY); z.SetLayer(pcbnew.F_Mask if side=='F' else pcbnew.B_Mask); ps=pcbnew.SHAPE_POLY_SET(); ps.NewOutline(); [ps.Append(V(x,y)) for x,y in list(m.exterior.coords)[:-1]]; z.SetPolyShape(ps); z.SetFilled(True); z.SetWidth(0); MF.Add(z)
def text(t,x,y,s=1.,side='F',a=0,just='c'):
    k=pcbnew.PCB_TEXT(b); k.SetText(t); k.SetPosition(V(x,y)); k.SetLayer(pcbnew.F_SilkS if side=='F' else pcbnew.B_SilkS); k.SetTextSize(VECTOR2I(FromMM(s),FromMM(s))); k.SetTextThickness(FromMM(max(.1,s*.15))); k.SetMirrored(side!='F'); k.SetTextAngleDegrees(a)
    if just=='l': k.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    b.Add(k); return k
for t in B['text']: text(*t)
# reference designators on free silkscreen next to their part, else on the fabrication drawing
R=lambda bb,m=0:box(ToMM(bb.GetLeft())-m,ToMM(bb.GetTop())-m,ToMM(bb.GetRight())+m,ToMM(bb.GetBottom())+m); occ=[Point(h[0],h[1]).buffer(h[2]+.12) for h in hole if h[2]>.4]; maskF=uu([Polygon(p[0],p[1:]) for s,p in B['mask'] if s=='F']) if B['mask'] else Polygon()
for t in b.GetDrawings():
    if t.GetLayer()==pcbnew.F_SilkS: occ.append(R(t.GetBoundingBox(),.1))
RFR=('PS','TL','AN','DI','WD','MA'); ns=nh=0
for fp in b.GetFootprints():
    if fp.GetReference()[:2] in RFR: continue
    for d in list(fp.GraphicalItems()):
        if d.GetLayer()==pcbnew.F_SilkS:
            q=R(d.GetBoundingBox(),.05)
            if maskF.intersects(q) or not edge.buffer(.3).contains(q): d.SetLayer(pcbnew.F_Fab)
            else: occ.append(R(d.GetBoundingBox(),.05))
    for p in fp.Pads(): occ.append(R(p.GetBoundingBox(),.08))
PB=[(fp.GetReference(),R(p.GetBoundingBox(),.06)) for fp in b.GetFootprints() for p in fp.Pads()]; US=[(fp.GetReference(),R(d.GetBoundingBox(),.02)) for fp in b.GetFootprints() if fp.GetReference()[:1] in 'UJQY' for d in fp.GraphicalItems() if d.GetLayer()==pcbnew.F_SilkS and d.GetClass()!='PCB_TEXT']
for fp in b.GetFootprints():
    r_=fp.GetReference()
    for d in list(fp.GraphicalItems()):
        if d.GetLayer()!=pcbnew.F_SilkS or d.GetClass()=='PCB_TEXT': continue
        q=R(d.GetBoundingBox()); full=d.GetClass()=='PCB_SHAPE' and min(q.bounds[2]-q.bounds[0],q.bounds[3]-q.bounds[1])<1.
        if full and (any(a!=r_ and k.intersects(q) for a,k in PB) or (r_[0] in 'RCL' and any(a!=r_ and k.intersects(q) for a,k in US))): d.SetLayer(pcbnew.F_Fab)
OT=None
for pas in (0,1):
    for fp in b.GetFootprints():
        r=fp.GetReference(); t=fp.Reference(); big=r[0] in 'UQJYDF' or r[:2] in('L6','TP','JP')
        if r[:2] in RFR or not r or r[0]=='H': t.SetVisible(False); continue
        if big!=(pas==0): continue
        sz=.8 if big else .5; t.SetTextSize(VECTOR2I(FromMM(sz),FromMM(sz))); t.SetTextThickness(FromMM(.12 if big else .08)); t.SetKeepUpright(True); wd=len(r)*sz*.95+.1; ht=sz*1.35; c=fp.GetPosition(); cx,cy=ToMM(c.x),ToMM(c.y); bb=uu([R(p.GetBoundingBox()) for p in fp.Pads()]+[R(d.GetBoundingBox()) for d in fp.GraphicalItems() if d.GetLayer() in(pcbnew.F_SilkS,pcbnew.F_Fab) and d.GetClass()!='PCB_TEXT']).bounds; best=None; T_=STRtree(occ)
        for ang,w_,h_ in ((0,wd,ht),(90,ht,wd)):
            for px,py in [((bb[0]+bb[2])/2+k*.4,bb[1]-h_/2-.06) for k in range(-4,5)]+[((bb[0]+bb[2])/2+k*.4,bb[3]+h_/2+.06) for k in range(-4,5)]+[(bb[0]-w_/2-.06,(bb[1]+bb[3])/2+k*.4) for k in range(-4,5)]+[(bb[2]+w_/2+.06,(bb[1]+bb[3])/2+k*.4) for k in range(-4,5)]+([((bb[0]+bb[2])/2,(bb[1]+bb[3])/2)] if big else []):
                q=box(px-w_/2,py-h_/2,px+w_/2,py+h_/2)
                if not edge.contains(q) or maskF.intersects(q) or any(occ[o].intersects(q) for o in T_.query(q)): continue
                dd=math.hypot(px-cx,py-cy)
                if best is None or dd<best[0]: best=(dd,px,py,ang,q)
        t.SetVisible(True)
        if best: t.SetLayer(pcbnew.F_SilkS); t.SetPosition(V(best[1],best[2])); t.SetTextAngleDegrees(best[3]); occ.append(best[4]); ns+=1
        else: t.SetLayer(pcbnew.F_Fab); t.SetPosition(c); nh+=1
print('references on silkscreen',ns,'only on the fabrication drawing',nh)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.BuildConnectivity(); pcbnew.SaveBoard(f'{D}/ppar_{PR}.kicad_pcb',b); print('unconnected',b.GetConnectivity().GetUnconnectedCount(False))
