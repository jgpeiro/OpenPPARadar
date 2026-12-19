"""Transmit and receive array in openEMS (a second, independent solver). Boards one above the other, y along the columns.
run(tag, cols, walls, g, ...): cols = x of the columns; walls=True: magnetic walls at +-3 mm, an endless row of equal columns"""
import os,sys,json,time,pickle,numpy as np
from CSXCAD import ContinuousStructure; from openEMS import openEMS
Lp,Lc,Ll,yo,wl=json.load(open('/home/claude/ppar/em/col7_best.json')); Wp=3.4; h=.508; HERE='/home/claude/ppar/em/oe/'
yc=[-3*(Lp+Ll)-(Lc-Lp)/2+i*(Lp+Ll) for i in range(3)]+[0]+[(Lc-Lp)/2+(i+1)*(Lp+Ll) for i in range(3)]; LL=[Lp]*3+[Lc]+[Lp]*3
def edges(E,fine):
    """thirds rule: E = [(position, side on which the metal lies (+1/-1))]"""
    L=[]
    for e,s in E: L+=[e+s*fine/3,e-s*2*fine/3]
    L=sorted(L); o=[L[0]]
    for q in L[1:]:
        if q-o[-1]>fine*.4: o.append(q)
    return o
def grade(L,lo,hi,coarse,rat=1.5,extra=()):
    L=sorted(set([lo,hi]+list(L)+list(extra))); o=[L[0]]
    for i,(a,b) in enumerate(zip(L[:-1],L[1:])):
        d=b-a; sa=o[-1]-o[-2] if len(o)>1 else (L[i+2]-b if i+2<len(L) else coarse); sb=L[i+2]-b if i+2<len(L) else coarse; l,r=[a],[b]; da,db_=sa,sb
        while r[-1]-l[-1]>1.02*max(min(da*rat,coarse),min(db_*rat,coarse))*1.15:
            if da<=db_: da=min(da*rat,coarse); l.append(l[-1]+da)
            else: db_=min(db_*rat,coarse); r.append(r[-1]-db_)
        if len(l)>1 and len(r)>1 and r[-1]-l[-1]<.45*min(da,db_): l.pop()
        o+=l[1:]+r[::-1]
    return np.array(o)
def run(tag,cols,walls=False,g=10.,exc={0:(1.,0.)},strip=None,window=None,slot=False,single=False,dummy=(),fine=.15,coarse=.5,H=9.,band=(26,2.),nrts=60000,end=1e-4,nz=4,verbose=True,wall=None,threads=1,side=False):
    FD=openEMS(NrTS=nrts,EndCriteria=end); FD.SetGaussExcite(band[0]*1e9,band[1]*1e9); sx='PMC' if walls else 'PML_8'; FD.SetBoundaryCond([sx,sx,'PML_8','PML_8','PML_8' if slot else 'PEC','PML_8'])
    CS=ContinuousStructure(); FD.SetCSX(CS); M=CS.GetGrid(); M.SetDeltaUnit(1e-3); YT=[0.] if single else [0.,80.+g]; mx=12+(5 if side else 0); xl,xr=(-3,3) if walls else (min(cols+list(dummy))-mx,max(cols+list(dummy))+mx); yl,yh=yc[0]-Lp/2-10,YT[-1]+yc[-1]+Lp/2+10
    sub=CS.AddMaterial('ro4003c',epsilon=3.55,kappa=2*np.pi*26e9*8.854e-12*3.55*.0027); cu=CS.AddConductingSheet('cu',conductivity=4e7,thickness=35e-6)
    # board 1 occupies y = -27 .. 53, board 2 the same plus 80 + g (pins at 27 mm from the upper edge)
    bd=[(yl-9,yh+9)] if single else [(yl-9,53.),(80+g-27,yh+9)]
    for a,b in bd: sub.AddBox([xl-9,a,-h],[xr+9,b,0],priority=1)
    if not single:
        gm=CS.AddMetal('body')
        if slot: [gm.AddBox([xl-9,a,-h-1.2],[xr+9,b,-h],priority=2) for a,b in bd]
        for a,b in ((33.,53.),(80+g-27,80+g-25)): gm.AddBox([xl-9,a,0],[xr+9,b,0],priority=3); gm.AddBox([xl-9,a,-h],[xr+9,a,0],priority=3); gm.AddBox([xl-9,b,-h],[xr+9,b,0],priority=3)      # top ground around the antenna area, with its via rows
        if not slot: gm.AddBox([xl-9,53.,-h],[xr+9,80+g-27,-h],priority=3)
        if strip:                                             # absorber between the arrays: y from, to, height
            ab=CS.AddMaterial('abs',epsilon=strip.get('er',6.),kappa=2*np.pi*26e9*8.854e-12*strip.get('er',6.)*strip.get('tan',.5),mue=strip.get('mu',1.),sigma=2*np.pi*26e9*4e-7*np.pi*strip.get('mu',1.)*strip.get('tm',0.)); ab.AddBox([xl-9,strip['y0'],0 if not strip.get('z0') else strip['z0']],[xr+9,strip['y1'],strip['h']],priority=2)
        if wall: gm.AddBox([xl-9,wall['y'],-h],[xr+9,wall['y']+wall.get('t',1.),wall['h']],priority=5)
    if side:                                              # matched absorber along both long sides, 8 mm thick, standing for the absorber-lined housing
        sa=CS.AddMaterial('side',epsilon=1.,kappa=.66,mue=1.,sigma=.66*376.73**2)
        for a,b in ((xl-9,xl+8.),(xr-8.,xr+9)): sa.AddBox([a,yl-9,0],[b,yh+9,H+9],priority=0)
    if window: wd=CS.AddMaterial('win',epsilon=window['er'],kappa=2*np.pi*26e9*8.854e-12*window['er']*window.get('tan',.006)); wd.AddBox([xl-9,yl-9,window['z']],[xr+9,yh+9,window['z']+window['t']],priority=1)
    xe=[];ye=[];P=[];num=0
    for x in list(cols)+list(dummy): xe+=[(x-Wp/2,1),(x+Wp/2,-1)]
    xe_=edges(xe,fine)
    for x in list(cols)+list(dummy): xe_+=[x-.067,x+.067,x-.18,x+.18]
    for y0 in YT:
        for y,l in zip(yc,LL): ye+=[(y0+y-l/2,1),(y0+y+l/2,-1)]
    ye_=edges(ye,fine)+[y0+yo+d for y0 in YT for d in (-.1,.1)]
    if not single: ye_+=[33.,53.,80+g-27,80+g-25]+([strip['y0'],strip['y1']] if strip else [])+([wall['y'],wall['y']+wall.get('t',1.)] if wall else [])
    xs=grade(xe_,xl,xr,coarse); ys=grade(ye_,yl,yh,coarse)
    z0=list(np.linspace(-h,0,nz+1)); zt=[0.]; dz=h/nz
    fx=sorted([v for v in ([window['z'],window['z']+window['t']] if window else [])+([strip['h']] if strip else [])+([strip['z0']] if strip and strip.get('z0') else [])+([wall['h']] if wall else [])])
    zz=grade(z0+[dz,2*dz]+fx,-h if not slot else -h-1.2,H,coarse); zz=np.r_[[-h-1.2-.5*i for i in range(22,0,-1)],zz] if slot else zz; xs=xs if walls else np.r_[xl-.5*np.arange(8,0,-1),xs,xr+.5*np.arange(1,9)]; ys=np.r_[yl-.5*np.arange(8,0,-1),ys,yh+.5*np.arange(1,9)]; zz=np.r_[zz,H+.5*np.arange(1,9)]
    M.AddLine('x',xs); M.AddLine('y',ys); M.AddLine('z',zz)
    for k,y0 in enumerate(YT):
        for x in list(cols)+list(dummy):
            for y,l in zip(yc,LL): cu.AddBox([x-Wp/2,y0+y-l/2,0],[x+Wp/2,y0+y+l/2,0],priority=10)
            for i in range(6): cu.AddBox([x-wl/2,y0+yc[i]+LL[i]/2,0],[x+wl/2,y0+yc[i+1]-LL[i+1]/2,0],priority=10)
        for i,x in enumerate(cols):
            e,d=exc.get(i,(0.,0.)) if k==0 else (0.,0.); P.append(FD.AddLumpedPort(num+1,50,[x-.067,y0+yo-.1,-h],[x+.067,y0+yo+.1,0],'z',excite=e,delay=d,priority=20)); num+=1
    n=len(xs)*len(ys)*len(zz); verbose and print(tag,'cells %.2fM'%(n/1e6),len(xs),len(ys),len(zz),'smallest',np.diff(xs).min().round(3),np.diff(ys).min().round(3),np.diff(zz).min().round(3),flush=True)
    t0=time.time(); sp=HERE+'t_'+tag; FD.Run(sp,cleanup=True,verbose=0,numThreads=threads); f=np.linspace(25e9,27e9,81); os.makedirs(sp,exist_ok=True)
    for q in P: q.CalcPort(sp,f)
    o=dict(f=f,inc=np.array([q.uf_inc for q in P]),ref=np.array([q.uf_ref for q in P]),t=time.time()-t0,cells=n,cols=list(cols)); pickle.dump(o,open(HERE+tag+'.pkl','wb')); return o
