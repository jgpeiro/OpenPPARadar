"""Minimal KiCad 9/10 schematic writer. All coordinates are in grid units of 1.27 mm, y down."""
import re,uuid,math
G=1.27; SD='/opt/k10/usr/share/kicad/symbols/'; NS=uuid.UUID('6f1c6c1e-0000-4000-8000-0000000000aa')
uid=lambda *a:str(uuid.uuid5(NS,'/'.join(map(str,a))))
q=lambda s:'"'+str(s).replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"'
n=lambda v:('%.4f'%v).rstrip('0').rstrip('.') if '.' in '%.4f'%v else str(v)
def block(t,i):
    d=0;k=i;s=False
    while True:
        ch=t[k]
        if s:
            if ch=='\\': k+=1
            elif ch=='"': s=False
        elif ch=='"': s=True
        elif ch=='(': d+=1
        elif ch==')':
            d-=1
            if d==0: return t[i:k+1]
        k+=1
_lib={}
class LibSym:
    def __init__(s,lib,name,path=None):
        path=path or SD+lib+'.kicad_sym'
        if path not in _lib: _lib[path]=open(path).read()
        t=_lib[path]; i=re.search(r'\(symbol "'+re.escape(name)+r'"\s',t).start(); b=block(t,i); e=re.search(r'\(extends "([^"]+)"\)',b)
        if e:
            p=e.group(1); j=re.search(r'\(symbol "'+re.escape(p)+r'"\s',t).start(); pb=block(t,j); props=dict((m.group(1),block(b,m.start())) for m in re.finditer(r'\(property "([^"]+)"',b))
            for k,v in props.items():
                m=re.search(r'\(property "'+re.escape(k)+'"',pb)
                if m: pb=pb[:m.start()]+v+pb[m.start()+len(block(pb,m.start())):]
            b=pb.replace('(symbol "'+p+'"','(symbol "'+name+'"',1); b=re.sub(r'\(symbol "'+re.escape(p)+r'_(\d+)_(\d+)"',lambda m:f'(symbol "{name}_{m.group(1)}_{m.group(2)}"',b)
        s.id=f'{lib}:{name}'; s.text=b.replace(f'(symbol "{name}"',f'(symbol "{s.id}"',1); s.props={m.group(1):m.group(2) for m in re.finditer(r'\(property "([^"]+)" "((?:[^"\\]|\\.)*)"',b)}
        s.pins={}; s.units=set(); s.power='(power' in b[:400]
        for m in re.finditer(r'\(symbol "'+re.escape(name)+r'_(\d+)_(\d+)"',b):
            u=int(m.group(1)); ub=block(b,m.start()); 
            if int(m.group(2))>1: continue
            if u: s.units.add(u)
            for pm in re.finditer(r'\(pin (\w+) \w+',ub):
                pb=block(ub,pm.start()); at=re.search(r'\(at ([-\d.]+) ([-\d.]+)',pb); num=re.search(r'\(number "([^"]*)"',pb).group(1); nm=re.search(r'\(name "([^"]*)"',pb).group(1)
                s.pins[num]=(float(at.group(1)),float(at.group(2)),u,nm,pm.group(1))
cache={}
def lib(l,name,path=None):
    k=(l,name)
    if k not in cache: cache[k]=LibSym(l,name,path)
    return cache[k]
def xf(x,y,a,m):
    if m=='x': y=-y
    if m=='y': x=-x
    u,v=x,-y
    for _ in range(int(a)//90): u,v=v,-u
    return u,v
class Inst:
    def pin(s,k):
        x,y,u,nm,ty=s.L.pins[str(k)]; u,v=xf(x,y,s.a,s.m); return (round(s.x+u/G,3),round(s.y+v/G,3))
class Sheet:
    def __init__(s,name,file,title,paper='A3'):
        s.name,s.file,s.title,s.paper=name,file,title,paper; s.inst=[];s.wires=[];s.o=[];s.sub=[];s.hl=[];s.nc=[];s.lb=[];s.paths=[]; s.id=uid('sheet',file)
    def sym(s,L,ref,val,x,y,a=0,m=None,fp='',unit=1,rp=None,vp=None,props=None,hide_val=False,bom=True,dnp=False,just=None):
        i=Inst(); i.L,i.ref,i.val,i.x,i.y,i.a,i.m,i.fp,i.unit,i.rp,i.vp,i.props,i.hv,i.bom,i.dnp,i.just=L,ref,val,x,y,a,m,fp,unit,rp,vp,props or {},hide_val,bom,dnp,just
        i.uuid=uid(s.file,ref,unit,x,y); s.inst.append(i); return i
    def w(s,*p):
        p=[tuple(a) for a in p]
        for a,b in zip(p[:-1],p[1:]):
            if a==b: continue
            assert a[0]==b[0] or a[1]==b[1],(s.file,'diagonal',a,b)
            s.wires.append((a,b))
    def hv(s,a,b): s.w(a,(b[0],a[1]),b)
    def vh(s,a,b): s.w(a,(a[0],b[1]),b)
    def label(s,p,t,a=0): s.lb.append((p,t,a))
    def hlabel(s,p,t,a=0,shape='bidirectional'): s.hl.append((p,t,a,shape))
    def noc(s,p): s.nc.append(p)
    def text(s,x,y,t,size=1.6,bold=False): s.o.append(f'(text {q(t)} (exclude_from_sim no) (at {n(x*G)} {n(y*G)} 0) (effects (font (size {size} {size}){" (bold yes)" if bold else ""}) (justify left top)) (uuid {q(uid(s.file,"t",x,y,t[:20]))}))')
    def box(s,x,y,w,h): s.o.append(f'(rectangle (start {n(x*G)} {n(y*G)}) (end {n((x+w)*G)} {n((y+h)*G)}) (stroke (width 0.15) (type dash)) (fill (type none)) (uuid {q(uid(s.file,"r",x,y,w,h))}))')
    def sheet(s,child,name,x,y,w,h,pins):
        """pins: (name, side 'l'/'r'/'t'/'b', offset, shape)"""
        u=uid(s.file,'sub',name); s.sub.append((child,name,x,y,w,h,pins,u)); return {p[0]:((x if p[1]=='l' else x+w) if p[1] in 'lr' else x+p[2],(y+p[2]) if p[1] in 'lr' else (y if p[1]=='t' else y+h)) for p in pins}
    def junctions(s):
        ends={}; 
        for a,b in s.wires:
            for p in (a,b): ends[p]=ends.get(p,0)+1
        pts=set(ends); pins={}
        for i in s.inst:
            for k,v in i.L.pins.items():
                if v[2] in (0,i.unit): p=i.pin(k); pins[p]=pins.get(p,0)+1
        for p,_,_ in s.lb: pass
        J=set()
        for p in set(ends)|set(pins):
            c=ends.get(p,0)+pins.get(p,0)
            for a,b in s.wires:
                if p not in(a,b) and ((a[0]==b[0]==p[0] and min(a[1],b[1])<p[1]<max(a[1],b[1])) or (a[1]==b[1]==p[1] and min(a[0],b[0])<p[0]<max(a[0],b[0]))): c+=2
            if c>=3: J.add(p)
        return J
    def write(s,proj,refmap=None):
        """s.paths: list of (path, {ref:ref}) instances"""
        o=[f'(kicad_sch (version 20251028) (generator "lnb_gen") (generator_version "1.0") (uuid {q(s.id)}) (paper {q(s.paper)})',
           f'(title_block (title {q(s.title)}) (date "2026-12-19") (rev "C") (company "OpenPPARadar") (comment 1 "Licence: CERN-OHL-S-2.0") (comment 2 "Generated by script; values from calc/, em/ and sim/"))','(lib_symbols']
        seen=set()
        for i in s.inst:
            if i.L.id not in seen: seen.add(i.L.id); o.append(i.L.text)
        o.append(')')
        for p in s.junctions(): o.append(f'(junction (at {n(p[0]*G)} {n(p[1]*G)}) (diameter 0) (color 0 0 0 0) (uuid {q(uid(s.file,"j",p))}))')
        for p in s.nc: o.append(f'(no_connect (at {n(p[0]*G)} {n(p[1]*G)}) (uuid {q(uid(s.file,"nc",p))}))')
        for k,(a,b) in enumerate(s.wires): o.append(f'(wire (pts (xy {n(a[0]*G)} {n(a[1]*G)}) (xy {n(b[0]*G)} {n(b[1]*G)})) (stroke (width 0) (type default)) (uuid {q(uid(s.file,"w",k,a,b))}))')
        for p,t,a in s.lb: o.append(f'(label {q(t)} (at {n(p[0]*G)} {n(p[1]*G)} {a}) (effects (font (size 1.27 1.27)) (justify {"right" if a in (180,270) else "left"} bottom)) (uuid {q(uid(s.file,"l",p,t))}))')
        for p,t,a,sh in s.hl: o.append(f'(hierarchical_label {q(t)} (shape {sh}) (at {n(p[0]*G)} {n(p[1]*G)} {a}) (effects (font (size 1.27 1.27)) (justify {"right" if a in (180,270) else "left"})) (uuid {q(uid(s.file,"h",p,t))}))')
        o+=s.o
        for i in s.inst:
            vert=i.a in(90,270)
            rp=i.rp or ((0,-3.8 if i.ref[0]=='C' else -3.3) if vert else (2.0,-.8)); vp=i.vp or ((0,-2.5 if i.ref[0]=='C' else -2.0) if vert else (2.0,.8)); hj=lambda p:(i.just if i.just is not None else ('' if p[0]==0 else ('(justify left)' if (p[0]>0)!=(i.a in(90,180)) else '(justify right)')))
            ang=90 if vert else 0
            P=[('Reference',i.ref,rp,i.L.power or i.ref.startswith('#')),('Value',i.val,vp,i.hv),('Footprint',i.fp,(0,0),True),('Datasheet',i.props.get('Datasheet',i.L.props.get('Datasheet','~')),(0,0),True),('Description',i.props.get('Description',i.L.props.get('Description','')),(0,0),True)]+[(k,v,(0,0),True) for k,v in i.props.items() if k not in('Datasheet','Description')]
            m=f' (mirror {i.m})' if i.m else ''
            t=f'(symbol (lib_id {q(i.L.id)}) (at {n(i.x*G)} {n(i.y*G)} {i.a}){m} (unit {i.unit}) (exclude_from_sim no) (in_bom {"yes" if i.bom else "no"}) (on_board yes) (dnp {"yes" if i.dnp else "no"}) (uuid {q(i.uuid)})'
            for k,v,p,h in P: t+=f' (property {q(k)} {q(v)} (at {n((i.x+p[0])*G)} {n((i.y+p[1])*G)} {ang}) {"(hide yes) " if h else ""}(effects (font (size 1.27 1.27)) {hj(p)}))'
            for k,v in i.L.pins.items(): 
                if v[2] in(0,i.unit): t+=f' (pin {q(k)} (uuid {q(uid(i.uuid,k))}))'
            t+=f' (instances (project {q(proj)}'+''.join(f' (path {q(pa)} (reference {q(f(i.ref))}) (unit {i.unit}))' for pa,f in s.paths)+')))'; o.append(t)
        for child,name,x,y,w,h,pins,u in s.sub:
            t=f'(sheet (at {n(x*G)} {n(y*G)}) (size {n(w*G)} {n(h*G)}) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (fields_autoplaced yes) (stroke (width 0.2) (type solid)) (fill (color 255 255 255 0)) (uuid {q(u)}) (property "Sheetname" {q(name)} (at {n(x*G)} {n(y*G-.8)} 0) (effects (font (size 1.6 1.6) (bold yes)) (justify left bottom))) (property "Sheetfile" {q(child.file)} (at {n(x*G)} {n((y+h)*G+.6)} 0) (effects (font (size 1.1 1.1)) (justify left top)))'
            for nm,side,off,sh in pins:
                px,py,an,ju={'l':(x,y+off,180,'left'),'r':(x+w,y+off,0,'right'),'t':(x+off,y,90,'right'),'b':(x+off,y+h,270,'left')}[side]
                t+=f' (pin {q(nm)} {sh} (at {n(px*G)} {n(py*G)} {an}) (uuid {q(uid(u,nm))}) (effects (font (size 1.27 1.27)) (justify {ju})))'
            t+=f' (instances (project {q(proj)}'+''.join(f' (path {q(pa)} (page {q(PAGES.get((child.file,name),"9"))}))' for pa,f in s.paths)+')))'; o.append(t)
        if not s.paths or s.paths[0][0].count('/')==1: o.append('(sheet_instances (path "/" (page "1")))')
        o.append('(embedded_fonts no))'); open(s.file,'w').write('\n'.join(o))
PAGES={}
