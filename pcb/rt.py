"""generic routing run: raster maps, C router, tracks.json"""
import json,ctypes,numpy as np,cv2,time,sys,collections,math,os
from shapely.geometry import Polygon,Point,box; from shapely.ops import unary_union as uu; from shapely.strtree import STRtree
SH=4; lib=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'libproute.so'))
X=lambda q:list(q.geoms) if hasattr(q,'geoms') else [q]
def run(dirn,W_,H_,layers,widths,allowed,planes={},skip=(),cl=.15,rv=.225,drill=.2,novia=None,g=.05,iters=40,tmax=1500,layercost=None,viacost=220,edge=None,verbose=True,only=None,prefix='',extra_fix=(),hole_gap=.25,clx={},rvx=None,hvia=()):
    """widths: function net -> list of widths; allowed: {layer: shapely region}; planes: net -> region where a via reaches its plane; clx: net -> additional clearance around its fixed copper"""
    O=json.load(open(dirn+'/copper.json')); W,H=int(round(W_/g)),int(round(H_/g)); L=len(layers); NL=max(o['l'] for o in O)+1
    nets=sorted({o['net'] for o in O if o['net']}); ID={n:i+1 for i,n in enumerate(nets)}
    ws=sorted({w for n in nets if n not in skip for w in widths(n)}); rc=np.array([w/2 for w in ws],float); NC=len(ws); t0=time.time()
    P=[]
    for o in O:
        for p in o['p']:
            if len(p)>2:
                q=Polygon(p); q=q if q.is_valid else q.buffer(0)
                if q.area>0: P.append((o,q))
    for l,q in extra_fix: P.append((dict(net='',l=l,ref='x',pad='',th=False,dr=0,x=0,y=0),q))
    def fill(img,q,val,clip=None):
        a,b,c,d=q.bounds; x0,y0,x1,y1=max(0,int(a/g)-2),max(0,int(b/g)-2),min(W,int(c/g)+3),min(H,int(d/g)+3)
        if x1<=x0 or y1<=y0: return
        m=np.zeros((y1-y0,x1-x0),np.uint8); T=lambda r:np.round(((np.array(r.coords)-[x0*g,y0*g])/g-.5)*2**SH).astype(np.int32)
        for k in X(q):
            if k.geom_type!='Polygon': continue
            cv2.fillPoly(m,[T(k.exterior)]+[T(i) for i in k.interiors],1,shift=SH)
        R=img[y0:y1,x0:x1]; 
        if val=='or': R|=m
        else: z=m>0; R[z&(R==0)]=val; R[z&(R!=0)&(R!=val)]=-1
    fix=[]; al=[]
    for l in layers: m=np.zeros((H,W),np.uint8); fill(m,allowed[l],'or'); al.append(m)
    e=.004
    for w in ws:
        for k,l in enumerate(layers):
            f=np.zeros((H,W),np.int16)
            for o,q in P:
                if o['l']==l: fill(f,q.buffer(w/2+max(cl,clx.get(o['net'],0))-e,6),ID.get(o['net'],-1))
            f[al[k]==0]=-1; fix.append(np.ascontiguousarray(f))
    fv=np.zeros((H,W),np.int16); R_=rvx or rv
    for o,q in P:
        fill(fv,q.buffer(R_+max(cl,clx.get(o['net'],0))-e,6),ID.get(o['net'],-1))
        if o['th']: fill(fv,Point(o['x'],o['y']).buffer(o['dr']/2+drill/2+hole_gap,12),-1)
        elif o['pad'] and o['l']==0: fill(fv,q.buffer(R_+.02),-1)
    va=np.zeros((H,W),np.uint8); nv=edge if edge is not None else box(0,0,W_,H_); nv=nv.difference(novia) if novia is not None else nv; fill(va,nv,'or'); fv[va==0]=-1; fv=np.ascontiguousarray(fv)
    # plane areas
    tg=np.zeros((H,W),np.uint8)
    for n,reg in planes.items():
        m=np.zeros((H,W),np.uint8); fill(m,reg,'or'); bad=(m==0)&(fv==ID.get(n,-5)); tg|=m      # vias of a plane net only where its plane is
    # clusters
    byn=collections.defaultdict(list); [byn[o['net']].append((o,q)) for o,q in P if o['net']]
    TM=[]; names=[]; pl=[]
    def seeds(cl_):
        s=set()
        for o,q in cl_:
            if o['l'] not in layers: continue
            k=layers.index(o['l']); r=q.buffer(-.06); r=r if r.area>0 else q.buffer(-.03); r=r if r.area>0 else q
            if o['ref']=='' or (o['pad']=='' and not o['th']): pass
            if o['th']: s.add(int(k*W*H+int(o['y']/g)*W+int(o['x']/g))); continue
            m=np.zeros((H,W),np.uint8); a,b,c,d=r.bounds; fill(m,r,'or'); ys,xs=np.nonzero(m[max(0,int(b/g)-2):int(d/g)+3,max(0,int(a/g)-2):int(c/g)+3]); ys=ys+max(0,int(b/g)-2); xs=xs+max(0,int(a/g)-2); s|={int(k*W*H+y*W+x) for y,x in zip(ys,xs)}
            if not len(ys): x,y=r.representative_point().coords[0]; s.add(int(k*W*H+int(y/g)*W+int(x/g)))
        return sorted(s)
    for n in nets:
        if n in skip or n.startswith('unconnected') or (only and n not in only): continue
        it=byn[n]; par=list(range(len(it)))
        def f(a):
            while par[a]!=a: par[a]=par[par[a]]; a=par[a]
            return a
        t=STRtree([q for _,q in it]); thp={}
        for a,(o,q) in enumerate(it):
            for b in t.query(q.buffer(.005)):
                if b>a and it[b][0]['l']==o['l'] and q.buffer(.005).intersects(it[b][1]): par[f(a)]=f(b)
            if o['th']:
                key=(round(o['x'],3),round(o['y'],3)); 
                if key in thp: par[f(a)]=f(thp[key])
                thp[key]=a
        G=collections.defaultdict(list); [G[f(a)].append(it[a]) for a in range(len(it))]; G=list(G.values())
        if n in planes:
            for i,c in enumerate(G):
                if any(o['th'] for o,_ in c): continue
                s=seeds(c)
                if s: names.append((n,i)); TM.append([s]); pl.append(2)
        elif len(G)>1:
            s=[seeds(c) for c in G]; s=[q for q in s if q]
            if len(s)>1: names.append((n,-1)); TM.append(s); pl.append(0)
    if verbose: print(f'{len(names)} connections, {NC} widths {ws}, raster {time.time()-t0:.0f}s',flush=True)
    # cells in pads must be usable by their own net even where a neighbour's margin reaches in
    cells=[]; ts=[]; nt=[]
    for T in TM:
        nt.append(len(T)); b=[len(cells)]
        for s in T: cells+=s; b.append(len(cells))
        ts+=b
    def score(i): n=names[i][0]; p=[np.array(s) for s in TM[i]]; a=np.concatenate(p)%(W*H); x,y=a%W,a//W; return (0 if pl[i] else 1)+.0001*((x.max()-x.min())+(y.max()-y.min()))
    od=sorted(range(len(names)),key=score); 
    cells=[];ts=[];nt=[]
    for i in od:
        nt.append(len(TM[i])); b=[len(cells)]
        for s in TM[i]: cells+=s; b.append(len(cells))
        ts+=b
    names=[names[i] for i in od]; pl=[pl[i] for i in od]; A=lambda v:np.ascontiguousarray(np.array(v,np.int32)); p=lambda a:a.ctypes.data_as(ctypes.c_void_p)
    ncls=[];clss=[]
    for n,_ in names: w=widths(n); ncls.append(len(w)); clss+=[ws.index(v) for v in w]
    FP=(ctypes.c_void_p*len(fix))(*[f.ctypes.data for f in fix]); ida,pla,nta,tsa,cea,nca,cla=map(A,([ID[n] for n,_ in names],pl,nt,ts,cells,ncls,clss)); st=np.zeros(len(names),np.int32); lw=A(layercost or [10]*L)
    lib.pf_init(W,H,L,NC,ctypes.c_double(g),p(rc),ctypes.c_double(rv),ctypes.c_double(cl),ctypes.c_double(drill+hole_gap),FP,p(fv),p(tg),p(lw),viacost)
    lib.pf_run(len(names),p(ida),p(pla),p(nta),p(tsa),p(cea),p(nca),p(cla),iters,ctypes.c_double(tmax),p(st))
    N=W*H; R=[]; XY={(int(o['y']/g)*W+int(o['x']/g)):(round(o['x'],4),round(o['y'],4)) for o in O if o['th']}; xy=lambda c:XY.get(c%N) or (round((c%N%W+.5)*g,4),round((c%N//W+.5)*g,4)); fail=[]
    for i,(n,k) in enumerate(names):
        m=lib.pf_len(i)
        if st[i]:
            c_=TM[od[i]][0][0]%(W*H); fail.append((n,round(c_%W*g,1),round(c_//W*g,1),int(st[i])))
        if not m: continue
        a=np.zeros(m,np.int32); lib.pf_get(i,p(a)); br=[]
        for c in a.tolist():
            if c<0: br.append((ws[-1-c],[]))
            else: br[-1][1].append(c)
        for w,c in br:
            seg=[c[0]]
            def flush(s):
                if len(s)<2: return
                q=[xy(v) for v in s]; o=[q[0]]
                for u,v,z in zip(q[:-2],q[1:-1],q[2:]):
                    if abs((v[0]-u[0])-(z[0]-v[0]))>1e-6 or abs((v[1]-u[1])-(z[1]-v[1]))>1e-6: o.append(v)
                o.append(q[-1]); R.append(dict(net=n,t='t',l=layers[s[0]//N],w=w,p=o))
            for u,v in zip(c[:-1],c[1:]):
                if u%N==v%N: flush(seg); R.append(dict(net=n,t='v',x=xy(u)[0],y=xy(u)[1])); seg=[v]
                else: seg.append(v)
            flush(seg)
            if pl[i]: R.append(dict(net=n,t='v',x=xy(c[-1])[0],y=xy(c[-1])[1]))
    json.dump(R,open(dirn+f'/{prefix}tracks.json','w')); L_=sum(math.dist(a,b) for r in R if r['t']=='t' for a,b in zip(r['p'][:-1],r['p'][1:]))
    print(f'routed {len(names)-len(fail)} of {len(names)}, {L_:.0f} mm of track, {sum(r["t"]=="v" for r in R)} vias, failed {fail[:40]}, {time.time()-t0:.0f}s',flush=True); return R,fail
