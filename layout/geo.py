"""RF copper as simulated, in board orientation (mm, x right, y DOWN, seen from the RF side). All polygons are shapely objects in local coordinates of their footprint."""
import sys,os,json; H_=os.path.dirname(os.path.abspath(__file__)); EM=os.path.join(H_,'../em'); sys.path.insert(0,EM); _c=os.getcwd(); os.chdir(EM)
import chan as C, divider as D
from shapely.geometry import box,Polygon,Point,MultiPolygon,LineString; from shapely.ops import unary_union as uu; from shapely.affinity import translate,scale
CP,CPT,CBB,CSH,COFF=C.geo3(); DVP,DVR,DVT=D.build(); PB={t:json.load(open(f'pb_{t}.json')) for t in C.O}; CV=json.load(open('colpin_best.json')); C7=json.load(open('col7_best.json')); os.chdir(_c)
w5=.414; XO=-2.08                         # channel line runs 2.08 mm left of the column centre
X=lambda g:list(g.geoms) if hasattr(g,'geoms') else [g]
fl=lambda g,x=0,y=0:translate(scale(g,1,-1,origin=(0,0)),x,y)      # model (y up) -> board (y down)
Y0,Y1=CPT[0]['y'],CPT[1]['y']; CH=Y1-Y0             # channel length between its ports
def noholes(p):
    """pieces without holes"""
    if not p.interiors: return [p] if p.area>1e-4 else []
    x=p.interiors[0].centroid.x; a,b,c,d=p.bounds; o=[]
    for k in (box(a-1,b-1,x+.01,d+1),box(x-.01,b-1,c+1,d+1)):
        for q in X(p.intersection(k)):
            if q.geom_type=='Polygon': o+=noholes(q)
    return o
# ---- phase shifter bits: model origin of each bit = footprint origin
EDGE=[-2.70,(CP[2].bounds[3]+CP[3].bounds[1])/2,(CP[4].bounds[3]+CP[5].bounds[1])/2,Y1]
PLEN=.22
def bit(i):
    t=C.O[i]; lh,lv,wa,la,wb,lb,lc,ls=PB[t]; off=COFF[i]; m=CP[0].intersection(box(-9,EDGE[i],9,EDGE[i+1])); m=[q for q in X(m) if q.area>.01]; assert len(m)==1; m=translate(m[0],0,-off)
    if i==0: m=m  # the stub lies below EDGE[0]
    xg=lh+w5/2+la; x0=xg+C.GAP; pads={'1':noholes(m)}; tb=.12
    pads['2']=[box(-w5/2,EDGE[i+1]-off-tb,w5/2,EDGE[i+1]-off)]; pads['1']=[q for p in pads['1'] for q in X(p.difference(box(-w5/2-1e-6,EDGE[i+1]-off-tb,w5/2+1e-6,9)))]
    for n,y in (('5',0),('3',lv)): k=box(xg-PLEN,y-wa/2,xg,y+wa/2); pads[n]=[k]; pads['1']=[q for p in pads['1'] for q in X(p.difference(k.buffer(1e-6,join_style=2)))]
    cold=[]
    for n,b,y,s in (('6','8',0,-1),('4','7',lv,1)):
        e=y+s*(wb/2+lc); xc=x0+lb-.10; full=translate(CP[1+2*i+(0 if s<0 else 1)],0,-off); hot=full.intersection(box(x0-.1,y-wb/2,x0+lb+.1,y+wb/2)); pads[n]=[hot]; vx=max(xc-.17,-XO+2.22); r=full.difference(hot.buffer(1e-6,join_style=2)); r=uu([r]+([box(xc-.1,e+s*.3-.225,vx,e+s*.3+.225),Point(vx,e+s*.3).buffer(.225,8)] if vx>xc else [])); pads[b]=noholes(X(r)[0]); cold.append((vx,-(e+s*.3)))
    return dict(pads={k:[fl(q) for q in v] for k,v in pads.items()},dio=[(xg+C.GAP/2,0.),(xg+C.GAP/2,-lv)],cold=dict(zip(('8','7'),cold)),ties=['1, 2, 3, 5','4, 7','6, 8'])
BITS=[bit(i) for i in range(3)]
# ---- bias return stub with the channel input; origin = channel input port
def tl():
    m=CP[0].intersection(box(-9,Y0,9,EDGE[0])); xe,ys,ws=CSH[0]; k=box(xe-.30,ys-ws/2,xe,ys+ws/2); a=m.difference(k.buffer(1e-6,join_style=2))
    return dict(pads={'1':[fl(translate(q,0,-Y0)) for q in X(a) if q.area>1e-4]},via=(xe+.16,-(ys-Y0)),end=fl(translate(box(xe-.30,ys-ws/2,xe+.16,ys+ws/2),0,-Y0)),ties=['1, 2'])
TLB=tl()
# ---- jogs between a vertical line at x=0 (below) and one at x=dx (above), horizontal run at height 0
def jog(y0,ym,y1,xa,xb):
    """board coordinates: from (xa,y0) to (xb,y1), y0>y1 (upwards on the board)"""
    s=1 if xb>xa else -1; a=[D.seg((0,-(y0-ym)),(0,-w5/2),w5),D.corner(0,0,w5,s,-1),D.seg((s*w5/2,0),(xb-xa-s*w5/2,0),w5),D.corner(xb-xa,0,w5,-s,1),D.seg((xb-xa,w5/2),(xb-xa,ym-y1),w5)]
    return [fl(q,xa,ym) for q in D.fuse(a)]
# ---- antenna column; origin = feed pin
kL=CV[5]; Lp,Lc,Ll,wl=C7[0]*kL,C7[1]*kL,C7[2]*kL,C7[4]; YO=CV[4]; PINL=3.0
def ant():
    yc=[0.]
    for i in range(3): yc.append(yc[-1]+((Lc+Lp)/2 if i==0 else Lp)+Ll)
    yc=sorted({-y for y in yc}|set(yc)); p=uu([box(-1.7,y-(Lc if abs(y)<.1 else Lp)/2,1.7,y+(Lc if abs(y)<.1 else Lp)/2) for y in yc]+[box(-wl/2,yc[0],wl/2,yc[-1])]); p=fl(p,0,YO)       # model pin at +YO above the patch centre
    feed=uu([box(-CV[2]/2,0,CV[2]/2,CV[3])]+jog(PINL,1.95,0.,XO,0.)).union(Point(0,0).buffer(.25,16)); feed=X(feed.buffer(1e-4).buffer(-1e-4))[0]
    return dict(patch=p,feed=feed,ap=(CV[0],CV[1]),yc=[YO-y for y in yc],cav=(-2.6,-2.3,2.6,3.1))
ANT=ant()
# ---- divider: origin = input at the connector side (model b=0). Cut below the last dividers
YCUT=14.75; _m=uu([DVP[0],scale(DVP[0],-1,1,origin=(0,0))]).buffer(1e-4,join_style=2).buffer(-1e-4,join_style=2); XW=[-42,-30,-18,-6,6,18,30,42]
def div():
    b=X(_m.intersection(box(-99,-1,99,YCUT)))[0]; pads={'1':[]}; t=[box(x-w5/2,YCUT-.12,x+w5/2,YCUT) for x in XW]; b=b.difference(uu(t).buffer(1e-6,join_style=2)); pads['1']=[q for k in X(b) for q in noholes(k)]
    for i,k in enumerate(t): pads[str(i+2)]=[k]
    return dict(pads={k:[fl(q) for q in v] for k,v in pads.items()},ties=[', '.join(str(i) for i in range(1,10))])
DIV=div(); YR=DVR[0][1]
def wilk():
    b=translate(X(_m.intersection(box(2,YCUT,10,99)))[0],-6,-YCUT); yj=15.3-YCUT; i=b.intersection(box(-w5,-.1,w5,yj-.05)); r=b.difference(box(-w5,-.1,w5,yj-.05)); g=1e-6
    return dict(pads={'1':[fl(i)],'2':[fl(q) for q in X(r.intersection(box(-9,-1,-g,9))) if q.area>1e-4],'3':[fl(q) for q in X(r.intersection(box(g,-1,9,9))) if q.area>1e-4]},res=(0,-(YR-YCUT)),top=-(DVT-YCUT),ties=['1, 2, 3'])
WK=wilk()
pocket=lambda:box(CBB[0],Y0,CBB[2],Y1)
DEXT=None
if __name__=='__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; f,a=plt.subplots(1,5,figsize=(26,12)); col=['#e8a','#8ae','#ae8','#ea4','#aaa','#4cc','#c6c','#886','#f55']
    def dr(ax,pads,x=0,y=0):
        for i,(k,v) in enumerate(pads.items()):
            for q in v: ax.fill(*translate(q,x,y).exterior.xy,fc=col[i%9],ec='k',lw=.4); assert not q.interiors
    for i in range(3): dr(a[0],BITS[i]['pads'],i*6); [a[0].plot(i*6+x,y,'r+') for x,y in list(BITS[i]['cold'].values())+BITS[i]['dio']]
    dr(a[1],TLB['pads']); a[1].fill(*TLB['end'].exterior.xy,fc='y'); a[1].plot(*TLB['via'],'r+'); dr(a[2],dict(a=noholes(ANT['patch']),b=[ANT['feed']])); dr(a[3],DIV['pads']); dr(a[4],WK['pads']); a[4].plot(*WK['res'],'r+')
    [q.set_aspect('equal') or q.invert_yaxis() for q in a]; plt.tight_layout(); plt.savefig('/tmp/geo.png',dpi=60); print('channel length',CH,'wilk top',WK['top'],'DVT',DVT)
