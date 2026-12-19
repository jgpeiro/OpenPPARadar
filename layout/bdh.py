"""helpers shared by the board descriptions"""
import json,math,geo as G,numpy as np
from shapely.geometry import box,Polygon,Point,LineString; from shapely.ops import unary_union as uu; from shapely.affinity import translate
X=G.X; ext=lambda p:[(round(a,4),round(b,4)) for a,b in list(p.exterior.coords)[:-1]]; w5=G.w5
class Bd:
    def __init__(s,name,layers,thick):
        s.name=name; s.dir='/opt/k10/p/'+name; s.C=json.load(open(s.dir+'/parts.json')); s.d=dict(layers=layers,thick=thick,place={},bonly=[],copper=[],vias=[],tracks=[],zones=[],keep=[],mask=[],text=[],holes=[]); s.pockets=[]; s.rfnets=set(); s.nc=[0]*layers
    def net(s,r,p): return s.C[r]['nets'][p]
    def put(s,r,x,y,a=0): assert r in s.C,r; s.d['place'][r]=[round(x,4),round(y,4),a]
    def cu(s,l,n,g):
        for p in X(g):
            for q in G.noholes(p): s.d['copper'].append([l,n,ext(q)])
    def via(s,x,y,n,dr=.2,di=.45): s.d['vias'].append([round(x,4),round(y,4),n,dr,di])
    def pad(s,r,p,k=0):
        x,y,a=s.d['place'][r]; t=math.radians(a); q=[v for v in s.C[r]['pads'] if v[0]==str(p)][k]; return (x+q[1]*math.cos(t)+q[2]*math.sin(t),y-q[1]*math.sin(t)+q[2]*math.cos(t))
    def channel(s,k,lx,yin):
        """channel k, line at lx, input at board y = yin, output above"""
        Y=lambda m:yin-(m-G.Y0); K=100*k; s.put(f'TL{K+1}',lx,yin); s.rfnets.add(s.net(f'TL{K+1}','1'))
        for i in range(3):
            b=G.BITS[i]; r=f'PS{K+i+1}'; yo=Y(G.COFF[i]); s.put(r,lx,yo)
            for j,(x,y) in enumerate(b['dio']): s.put(f'D{K+2*i+j+1}',lx+x,yo+y)
            for pn,(x,y) in b['cold'].items(): s.via(lx+x,yo+y,s.net(r,pn),.2,.45)
            s.rfnets|={s.net(r,p) for p in '1235'}|{s.net(r,p) for p in '46'}
        s.pockets.append(box(lx+G.CBB[0],yin-G.CH,lx+G.CBB[2],yin)); return yin-G.CH
    def save(s): json.dump(s.d,open(s.dir+'/bd.json','w')); miss=[r for r in s.C if r not in s.d['place']]; assert not miss,miss
