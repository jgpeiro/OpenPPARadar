"""second look at the finished boards, read back from the board files only"""
import sys; sys.path.insert(0,'/p'); import kfix,pcbnew,math,json
from shapely.geometry import Polygon,Point,box; from shapely.ops import unary_union as uu
mm=pcbnew.ToMM
def P(ps):
    o=[]
    for i in range(ps.OutlineCount()):
        a=ps.Outline(i); e=[(mm(a.CPoint(k).x),mm(a.CPoint(k).y)) for k in range(a.PointCount())]; h=[[(mm(ps.Hole(i,j).CPoint(k).x),mm(ps.Hole(i,j).CPoint(k).y)) for k in range(ps.Hole(i,j).PointCount())] for j in range(ps.HoleCount(i))]
        if len(e)>2: o.append(Polygon(e,h).buffer(0))
    return uu(o) if o else Polygon()
def shp(it,l): q=pcbnew.SHAPE_POLY_SET(); it.TransformShapeToPolygon(q,l,0,5000,pcbnew.ERROR_INSIDE); return P(q)
for p in sys.argv[1:]:
    b=pcbnew.LoadBoard(f'/tmp/ppar_{p}/ppar_{p}.kicad_pcb'); NL=b.GetCopperLayerCount(); F,I1=pcbnew.F_Cu,pcbnew.In1_Cu; fill={}
    for z in b.Zones():
        if not z.GetIsRuleArea(): l=z.GetFirstLayer(); fill.setdefault(l,[]).append((z.GetNetname(),P(z.GetFilledPolysList(l))))
    rf=json.load(open(f'/p/{p}/rf.json'))['nets']; rfc=[]
    for fp in b.GetFootprints():
        for q in fp.Pads():
            if q.GetNetname() in rf and q.IsOnLayer(F): rfc.append(shp(q,F))
    for d in b.GetDrawings():
        if d.GetLayer()==F and d.GetNetname() in rf: rfc.append(shp(d,F))
    R=uu(rfc); g1=uu([q for n,q in fill[I1] if n=='GND']); gF=uu([q for n,q in fill[F] if n=='GND'])
    print(p,'RF copper %.0f mm2, part of it without ground below %.2f mm2, nearest poured ground %.2f mm'%(R.area,R.difference(g1).area,R.distance(gF)))
    tr=[t for t in b.GetTracks() if t.GetClass()!='PCB_VIA']; print('   tracks on the ground layer below the RF side',sum(t.GetLayer()==I1 for t in tr),' other-net tracks over/near RF copper',sum(t.GetLayer()==F and t.GetNetname() not in rf and shp(t,F).distance(R)<.3 for t in tr))
    if p!='core':
        B=pcbnew.B_Cu; ant=[(fp.GetReference(),uu([shp(q,B) for q in fp.Pads() if q.IsOnLayer(B)]+[shp(g,B) for g in fp.GraphicalItems() if g.GetLayer()==B])) for fp in b.GetFootprints() if fp.GetReference()[:2] in('AN','AD')]; A=uu([a for _,a in ant]); g2=uu([q for n,q in fill[pcbnew.In4_Cu] if n=='GND']); gB=uu([q for n,q in fill[B]])
        print('   antennas',len(ant),'area %.0f'%A.area,'without ground behind %.2f mm2'%A.difference(g2).area,'nearest poured copper %.2f mm'%A.distance(gB))
        near=[(t.GetNetname(),round(A.distance(Point(mm(t.GetPosition().x),mm(t.GetPosition().y)))-mm(t.GetWidth(B))/2,2)) for t in b.GetTracks() if t.GetClass()=='PCB_VIA']; print('   vias touching antenna copper',[n for n in near if n[1]<.1],'below 0.3 mm:',sum(.1<=n[1]<.3 for n in near))
        oth=[(fp.GetReference(),round(A.distance(shp(q,B)),2)) for fp in b.GetFootprints() if fp.GetReference()[:2] not in('AN','AD') for q in fp.Pads() if q.IsOnLayer(B) and A.distance(shp(q,B))<3]; print('   part pads near',oth)
