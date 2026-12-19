"""(KiCad Python) filled copper per layer and net, vias and pads of the finished board"""
import pcbnew,json,sys; sys.path.insert(0,'/p'); import kfix; from pcbnew import ToMM,FromMM
b=pcbnew.LoadBoard('/tmp/ppar_'+sys.argv[1]+'/ppar_'+sys.argv[1]+'.kicad_pcb'); LY=[pcbnew.F_Cu]+[pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.In3_Cu,pcbnew.In4_Cu][:b.GetCopperLayerCount()-2]+[pcbnew.B_Cu]; O=[]
def pol(ps):
    out=[]
    for i in range(ps.OutlineCount()):
        f=lambda o:[(round(ToMM(o.CPoint(k).x),4),round(ToMM(o.CPoint(k).y),4)) for k in range(o.PointCount())]; out.append([f(ps.Outline(i))]+[f(ps.Hole(i,j)) for j in range(ps.HoleCount(i))])
    return out
def item(it,net,kind,ref='',pad=''):
    for k,l in enumerate(LY):
        if it.IsOnLayer(l):
            ps=pcbnew.SHAPE_POLY_SET(); it.TransformShapeToPolygon(ps,l,0,FromMM(.005),pcbnew.ERROR_INSIDE); O.append(dict(l=k,net=net,kind=kind,ref=ref,pad=pad,p=pol(ps)))
for f in b.GetFootprints():
    for p in f.Pads(): item(p,p.GetNetname(),'pad',f.GetReference(),p.GetNumber())
for d in b.GetDrawings(): 
    if d.GetLayer() in LY: item(d,d.GetNetname(),'shape')
V=[]
for t in b.GetTracks():
    item(t,t.GetNetname(),'via' if isinstance(t,pcbnew.PCB_VIA) else 'track')
    if isinstance(t,pcbnew.PCB_VIA): V.append((ToMM(t.GetPosition().x),ToMM(t.GetPosition().y),ToMM(t.GetDrillValue()),t.GetNetname()))
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH: V.append((ToMM(p.GetPosition().x),ToMM(p.GetPosition().y),ToMM(p.GetDrillSize().x),p.GetNetname()))
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for k,l in enumerate(LY):
        if z.IsOnLayer(l): O.append(dict(l=k,net=z.GetNetname(),kind='zone',ref='',pad='',p=pol(z.GetFilledPolysList(l))))
json.dump(dict(cu=O,via=V),open('/p/'+sys.argv[1]+'/final.json','w')); print(len(O),len(V))
