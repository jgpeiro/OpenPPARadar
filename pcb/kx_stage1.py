"""(KiCad Python) board with footprints, RF copper and outline. Writes stage1.kicad_pcb and copper.json. argv: project"""
import pcbnew,json,math,sys,os; sys.path.insert(0,'/p'); import kfix; from pcbnew import VECTOR2I,FromMM,ToMM
PR=sys.argv[1]; D=f'/tmp/ppar_{PR}'; os.chdir('/p/'+PR); C=json.load(open('parts.json')); B=json.load(open('bd.json')); V=lambda x,y:VECTOR2I(FromMM(float(x)),FromMM(float(y)))
NL=B['layers']; LY=[pcbnew.F_Cu]+[pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.In3_Cu,pcbnew.In4_Cu][:NL-2]+[pcbnew.B_Cu]
b=pcbnew.BOARD(); b.SetCopperLayerCount(NL); ds=b.GetDesignSettings(); ds.SetBoardThickness(FromMM(B['thick'])); N={}
def net(n):
    if n not in N: N[n]=pcbnew.NETINFO_ITEM(b,n); b.Add(N[n])
    return N[n]
for c in C.values():
    for n in c['nets'].values(): net(n)
def load(l,f): return pcbnew.FootprintLoad(D+'/ppar.pretty' if l=='ppar' else f'/usr/share/kicad/footprints/{l}.pretty',f)
for r,c in C.items():
    l,f=c['fp'].split(':'); fp=load(l,f); fp.SetFPID(pcbnew.LIB_ID(l,f)); fp.SetReference(r); fp.SetValue(c['value']); fp.SetPath(pcbnew.KIID_PATH(c['path'])); fp.SetSheetname(c['sheet']); fp.SetSheetfile(''); b.Add(fp); x,y,a=B['place'][r]; fp.SetPosition(V(x,y)); fp.SetOrientationDegrees(a)
    fp.SetLocalClearance(None)
    if c['dnp']: fp.SetDNP(True)
    if c['nobom']: fp.SetExcludedFromBOM(True)
    for p in fp.Pads():
        n=c['nets'].get(p.GetNumber()); 
        if n: p.SetNet(net(n))
    for k,v in c['props'].items():
        if fp.HasField(k): fp.GetField(k).SetText(v)
        else: fp.SetField(k,v)
        fp.GetField(k).SetVisible(False)
    fp.Value().SetVisible(False)
for l,f,r,x,y,a in B.get('bonly',[]):
    fp=load(l,f); fp.SetFPID(pcbnew.LIB_ID(l,f)); fp.SetReference(r); b.Add(fp); fp.SetPosition(V(x,y)); fp.SetOrientationDegrees(a); fp.SetAttributes(fp.GetAttributes()|pcbnew.FP_BOARD_ONLY|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES); fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
def poly(pts,layer,w=0,fill=True):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_POLY); s.SetLayer(layer); ps=pcbnew.SHAPE_POLY_SET(); ps.NewOutline(); [ps.Append(V(x,y)) for x,y in pts]; s.SetPolyShape(ps); s.SetWidth(FromMM(w)); s.SetFilled(fill); b.Add(s); return s
for l,n,pts in B['copper']:
    s=poly(pts,LY[l]); n and s.SetNet(net(n))
for x,y,n,dr,di in B.get('vias',[]):
    v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetDrill(FromMM(dr)); v.SetWidth(FromMM(di)); v.SetNet(net(n)); v.SetRemoveUnconnected(True); v.SetKeepStartEnd(False); b.Add(v)
for l,n,w,pts in B.get('tracks',[]):
    for a,c in zip(pts[:-1],pts[1:]):
        t=pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(FromMM(w)); t.SetLayer(LY[l]); t.SetNet(net(n)); b.Add(t)
O_=B['outline']
for a,c in zip(O_,O_[1:]+O_[:1]):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(.1)); b.Add(s)
pcbnew.SaveBoard('stage1.kicad_pcb',b); b=pcbnew.LoadBoard('stage1.kicad_pcb'); O=[]
def polys(item,layer):
    ps=pcbnew.SHAPE_POLY_SET(); item.TransformShapeToPolygon(ps,layer,0,FromMM(.005),pcbnew.ERROR_OUTSIDE); out=[]
    for i in range(ps.OutlineCount()): o=ps.Outline(i); out.append([(round(ToMM(o.CPoint(k).x),4),round(ToMM(o.CPoint(k).y),4)) for k in range(o.PointCount())])
    return out
for fp in b.GetFootprints():
    for p in fp.Pads():
        th=p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH); dr=ToMM(p.GetDrillSize().x) if th else 0
        for k,l in enumerate(LY):
            if p.IsOnLayer(l) and (not th or p.FlashLayer(l) or k in (0,NL-1) or p.GetNetname()=='GND'): O.append(dict(net=p.GetNetname(),l=k,p=polys(p,l),ref=fp.GetReference(),pad=p.GetNumber(),th=th,dr=dr,x=ToMM(p.GetPosition().x),y=ToMM(p.GetPosition().y)))
            elif th: 
                x,y,q=ToMM(p.GetPosition().x),ToMM(p.GetPosition().y),dr/2; O.append(dict(net=p.GetNetname(),l=k,p=[[(x+q*math.cos(t*math.pi/8),y+q*math.sin(t*math.pi/8)) for t in range(16)]],ref=fp.GetReference(),pad=p.GetNumber(),th=True,dr=dr,x=x,y=y))
        if not any(p.IsOnLayer(l) for l in LY): continue
for d in b.GetDrawings():
    if d.GetLayer() in LY: O.append(dict(net=d.GetNetname(),l=LY.index(d.GetLayer()),p=polys(d,d.GetLayer()),ref='',pad='',th=False,dr=0,x=0,y=0))
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        for k in range(NL): O.append(dict(net=t.GetNetname(),l=k,p=polys(t,LY[k]) if k in (0,NL-1) else [[(ToMM(t.GetPosition().x)+ToMM(t.GetWidth(LY[k]))/2*math.cos(q*math.pi/8),ToMM(t.GetPosition().y)+ToMM(t.GetWidth(LY[k]))/2*math.sin(q*math.pi/8)) for q in range(16)]],ref='via',pad='',th=True,dr=ToMM(t.GetDrillValue()),x=ToMM(t.GetPosition().x),y=ToMM(t.GetPosition().y)))
    else: O.append(dict(net=t.GetNetname(),l=LY.index(t.GetLayer()),p=polys(t,t.GetLayer()),ref='trk',pad='',th=False,dr=0,x=0,y=0))
json.dump(O,open('copper.json','w')); print(PR,len(O),'copper items, stage 1 written')
