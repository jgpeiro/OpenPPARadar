import math,numpy as np,base64,io
INK='#191919';SUB='#5f5f5f';GRID='#e3e3e3';LINE='#8a8a8a'
RF,LO,IF,DC,CT='#257de0','#f47230','#00a383','#6a4ce2','#5f5f5f'
T={RF:'#e7f0fc',LO:'#fdece2',IF:'#dff5ef',DC:'#edeafc',CT:'#f1f1f1','cu':'#e9b48a','sub':'#dfeadb','fr':'#e6e6cf','al':'#cfd4da'}
esc=lambda s:str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
class S:
    def __init__(s,w,h,title): s.w,s.h,s.t=w,h,title; s.o=[]; s.mk=set()
    def raw(s,x): s.o.append(x); return s
    def rect(s,x,y,w,h,fill='#fff',st=INK,sw=1.2,r=0,dash=None,op=None):
        return s.raw(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{fill}" stroke="{st}" stroke-width="{sw}"'+(f' stroke-dasharray="{dash}"' if dash else '')+(f' opacity="{op}"' if op else '')+'/>')
    def circ(s,x,y,r,fill='#fff',st=INK,sw=1.2,dash=None): return s.raw(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}" stroke="{st}" stroke-width="{sw}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
    def line(s,*p,st=INK,sw=1.2,dash=None,a=None,b=None,close=False,fill='none',join='miter'):
        d='M'+' L'.join(f'{x:.2f} {y:.2f}' for x,y in p)+('Z' if close else ''); m=''
        for k,v in (('end',a),('start',b)):
            if v: s.mk.add(st); m+=f' marker-{k}="url(#m{st[1:]}{"s" if k=="start" else ""})"'
        return s.raw(f'<path d="{d}" fill="{fill}" stroke="{st}" stroke-width="{sw}" stroke-linejoin="{join}"'+(f' stroke-dasharray="{dash}"' if dash else '')+m+'/>')
    def path(s,d,st=INK,sw=1.2,fill='none',dash=None): return s.raw(f'<path d="{d}" fill="{fill}" stroke="{st}" stroke-width="{sw}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
    def text(s,x,y,t,size=11.5,fill=INK,a='middle',w=400,rot=None,ls=1.22):
        L=str(t).split('\n'); r=f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else ''
        o=f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}" text-anchor="{a}" font-weight="{w}"{r}>'
        if len(L)==1: o+=esc(L[0])
        else:
            for i,l in enumerate(L): o+=f'<tspan x="{x:.2f}" dy="{0 if i==0 else size*ls:.2f}">{esc(l)}</tspan>'
        return s.raw(o+'</text>')
    def box(s,x,y,w,h,t,c=CT,sub=None,size=11.5,r=3):
        s.rect(x,y,w,h,T.get(c,'#fff'),c,1.3,r); n=len(t.split('\n')); m=len(sub.split('\n')) if sub else 0
        H=n*size*1.2+m*10.2*1.2; y0=y+h/2-H/2+size*.92
        s.text(x+w/2,y0,t,size,w=600); 
        if sub: s.text(x+w/2,y0+n*size*1.2,sub,10.2,SUB)
        return s
    def arrow(s,*p,st=INK,sw=1.4,dash=None): return s.line(*p,st=st,sw=sw,a=1,dash=dash)
    def dim(s,x1,y1,x2,y2,t,off=0,size=10.5,tp=None,rot=None):
        s.line((x1,y1),(x2,y2),st=SUB,sw=.8,a=1,b=1)
        tx,ty=tp or ((x1+x2)/2,(y1+y2)/2-4); return s.text(tx,ty,t,size,SUB,rot=rot)
    # --- schematic symbols
    def gnd(s,x,y,k=1): 
        for i,w in enumerate((8,5,2)): s.line((x-w*k,y+i*3),(x+w*k,y+i*3),sw=1.2)
        return s
    def res(s,x,y,L,v='h',t=None,lab=None,tp='r'):
        if v=='h': s.rect(x,y-4.5,L,9,'#fff'); 
        else: s.rect(x-4.5,y,9,L,'#fff')
        if t: 
            if v=='h': s.text(x+L/2,y-8,t,10.5)
            else: s.text(x+(9 if tp=='r' else -9),y+L/2+(4 if '\n' not in t else -2),t,10.5,a='start' if tp=='r' else 'end')
        return s
    def cap(s,x,y,v='v',t=None,tp='r'):
        """v: plates horizontal, current vertical, occupying y..y+5 ; h: occupying x..x+5"""
        if v=='v': s.line((x-8,y),(x+8,y),sw=1.7); s.line((x-8,y+5),(x+8,y+5),sw=1.7); t and s.text(x+(12 if tp=='r' else -12),y+(6 if '\n' not in t else 0),t,10.5,a='start' if tp=='r' else 'end')
        else: s.line((x,y-8),(x,y+8),sw=1.7); s.line((x+5,y-8),(x+5,y+8),sw=1.7); t and s.text(x+2.5,y-12,t,10.5)
        return s
    def ind(s,x,y,L,v='h',t=None):
        n=4; r=L/n/2
        if v=='h': s.path(f'M{x} {y}'+''.join(f' a{r} {r} 0 0 1 {2*r} 0' for _ in range(n))); t and s.text(x+L/2,y-r-5,t,10.5)
        else: s.path(f'M{x} {y}'+''.join(f' a{r} {r} 0 0 1 0 {2*r}' for _ in range(n))); t and s.text(x+r+6,y+L/2+4,t,10.5,a='start')
        return s
    def tl(s,x,y,w,h,t=None,c=RF,tp='above'):
        s.rect(x,y,w,h,T[c],c,1.2); 
        if t: s.text(x+w/2,y-5 if tp=='above' else y+h+12,t,10.5)
        return s
    def dot(s,x,y,c=INK): return s.circ(x,y,2.4,c,c)
    def hemt(s,x,y,t=None):
        """gate at (x,y); drain (x+22,y-22); source (x+22,y+22)"""
        s.line((x,y),(x+10,y)); s.line((x+10,y-13),(x+10,y+13),sw=2); s.line((x+14,y-15),(x+14,y+15),sw=2)
        s.line((x+14,y-10),(x+22,y-10),(x+22,y-22)); s.line((x+14,y+10),(x+22,y+10),(x+22,y+22)); s.line((x+2,y),(x+9,y),a=1,sw=1); t and s.text(x+30,y+4,t,10.5,a='start',w=600); return s
    def pnp(s,x,y,flip=1,t=None):
        """base (x,y); emitter (x+18f,y-20); collector (x+18f,y+20)"""
        f=flip; s.circ(x+12*f,y,15,'#fff'); s.line((x,y),(x+6*f,y)); s.line((x+6*f,y-9),(x+6*f,y+9),sw=2)
        s.line((x+18*f,y-20),(x+18*f,y-11),(x+6.5*f,y-3.5),a=1,sw=1.2); s.line((x+6*f,y+4),(x+18*f,y+11),(x+18*f,y+20)); t and s.text(x+31*f,y+4,t,10.5,a='start' if f>0 else 'end',w=600); return s
    def diode(s,x,y,d='r',t=None,schottky=True):
        """centre x,y, 16 long"""
        q={'r':0,'d':90,'l':180,'u':270}[d]
        s.raw(f'<g transform="translate({x} {y}) rotate({q})"><path d="M-7 -7L-7 7L6 0Z" fill="#fff" stroke="{INK}" stroke-width="1.2"/><path d="M6 -7L6 7{"M6 -7h-3v3M6 7h3v-3" if schottky else ""}" fill="none" stroke="{INK}" stroke-width="1.4"/></g>'); t and s.text(x,y-12,t,10.5); return s
    def img(s,arr,x,y,w,h):
        from PIL import Image
        b=io.BytesIO(); Image.fromarray(arr).save(b,'PNG'); return s.raw(f'<image x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" preserveAspectRatio="none" href="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}"/>')
    def save(s,name):
        d=''.join(f'<marker id="m{c[1:]}" viewBox="0 0 8 8" refX="7.2" refY="4" markerWidth="7" markerHeight="7" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 .8L8 4L0 7.2Z" fill="{c}"/></marker><marker id="m{c[1:]}s" viewBox="0 0 8 8" refX=".8" refY="4" markerWidth="7" markerHeight="7" markerUnits="userSpaceOnUse" orient="auto"><path d="M8 .8L0 4L8 7.2Z" fill="{c}"/></marker>' for c in s.mk)
        x=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}" font-family="Inter, Arial, sans-serif" role="img"><title>{esc(s.t)}</title><defs>{d}</defs>'+'\n'.join(s.o)+'</svg>'
        open(name+'.svg','w').write(x); return x
class Chart:
    def __init__(c,s,x,y,w,h,xr,yr,xt,yt,xl,yl,log=False,fx=str,fy=str):
        c.s,c.x,c.y,c.w,c.h,c.xr,c.yr,c.log=s,x,y,w,h,xr,yr,log
        for v in yt: s.line((x,c.Y(v)),(x+w,c.Y(v)),st=GRID,sw=.8); s.text(x-6,c.Y(v)+4,fy(v),10.5,SUB,'end')
        for v in xt: s.line((c.X(v),y+h),(c.X(v),y+h+4),st=LINE,sw=.8); s.text(c.X(v),y+h+16,fx(v),10.5,SUB)
        s.line((x,y+h),(x+w,y+h),st=LINE,sw=1); s.text(x+w/2,y+h+32,xl,11,SUB); s.text(x-30,y-9,yl,11,SUB,'start')
    def X(c,v): 
        a,b=c.xr; 
        if c.log: v,a,b=math.log10(v),math.log10(a),math.log10(b)
        return c.x+(v-a)/(b-a)*c.w
    def Y(c,v): a,b=c.yr; return c.y+c.h-(v-a)/(b-a)*c.h
    def plot(c,f,v,col,sw=2,dash=None):
        lo,hi=c.yr; seg=[];P=[]
        f=np.asarray(f,float);v=np.asarray(v,float); m=(f>=c.xr[0]-1e-9)&(f<=c.xr[1]+1e-9); f,v=f[m],v[m]
        for i in range(len(f)):
            if lo<=v[i]<=hi:
                if not seg and i and not lo<=v[i-1]<=hi:
                    e=lo if v[i-1]<lo else hi; t=(e-v[i-1])/(v[i]-v[i-1]); seg.append((c.X(f[i-1]+t*(f[i]-f[i-1])),c.Y(e)))
                seg.append((c.X(f[i]),c.Y(v[i])))
            elif seg:
                e=lo if v[i]<lo else hi; t=(e-v[i-1])/(v[i]-v[i-1]); seg.append((c.X(f[i-1]+t*(f[i]-f[i-1])),c.Y(e))); P.append(seg); seg=[]
        if seg:P.append(seg)
        for q in P:
            if len(q)>1: c.s.line(*q,st=col,sw=sw,dash=dash,join='round')
    def pts(c,f,v,col,r=4):
        for a,b in zip(f,v): c.s.circ(c.X(a),c.Y(b),r,col,'#fff',1.6)
    def lab(c,f,v,t,dx=0,dy=0,a='start',w=600): c.s.text(c.X(f)+dx,c.Y(v)+dy,t,11,INK,a,w)
    def band(c,a,b,col,t=None):
        c.s.rect(c.X(a),c.y,c.X(b)-c.X(a),c.h,col,'none',0); t and c.s.text((c.X(a)+c.X(b))/2,c.y+12,t,10.5,SUB)
    def limit(c,p,t=None,tx=None,ty=None,a='start'): 
        c.s.line(*[(c.X(u),c.Y(v)) for u,v in p],st=INK,sw=1.4,dash='5 3'); t and c.s.text(tx,ty,t,10.5,INK,a)
