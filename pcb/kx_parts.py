"""(KiCad Python) netlist -> parts.json. argv: project"""
import pcbnew,re,json,sys,glob
PR=sys.argv[1]; D=f'/tmp/ppar_{PR}'; t=open(D+'/net.net').read()
def sexp(s):
    tok=re.findall(r'"(?:[^"\\]|\\.)*"|\(|\)|[^\s()]+',s); st=[[]]
    for k in tok:
        if k=='(': st.append([])
        elif k==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(k[1:-1].replace('\\"','"') if k[0]=='"' else k)
    return st[0][0]
N=sexp(t); get=lambda l,k:[x for x in l if isinstance(x,list) and x[0]==k]; C={}
for c in get(get(N,'components')[0],'comp'):
    g=lambda k:(get(c,k) or [[k,'']])[0][1]; sp=get(c,'sheetpath')[0]; pr=[(get(p,'name')[0][1],(get(p,'value') or [['','']])[0][1]) for p in get(c,'property')]
    C[g('ref')]=dict(value=g('value'),fp=g('footprint'),path=get(sp,'tstamps')[0][1]+get(c,'tstamps')[0][1],sheet=get(sp,'names')[0][1],dnp=any(k=='dnp' for k,_ in pr),nobom=any(k=='exclude_from_bom' for k,_ in pr),props={k:(get(c,k.lower()) or [[0,'']])[0][1] for k in ('Description','Datasheet')})
nets={}
for n in get(get(N,'nets')[0],'net'):
    nm=get(n,'name')[0][1]
    for k in get(n,'node'): nets.setdefault(get(k,'ref')[0][1],{})[get(k,'pin')[0][1]]=nm
MM=1e6
for r,c in C.items():
    l,f=c['fp'].split(':'); d=D+'/ppar.pretty' if l=='ppar' else f'/usr/share/kicad/footprints/{l}.pretty'; F=pcbnew.FootprintLoad(d,f); assert F,(r,c['fp'])
    F.BuildCourtyardCaches(); cy=F.GetCourtyard(pcbnew.F_CrtYd); b=cy.BBox() if cy.OutlineCount() else F.GetBoundingBox(False); c['box']=[b.GetLeft()/MM,b.GetTop()/MM,b.GetRight()/MM,b.GetBottom()/MM]
    c['pads']=[[p.GetNumber(),p.GetPosition().x/MM,p.GetPosition().y/MM,p.GetBoundingBox().GetWidth()/MM,p.GetBoundingBox().GetHeight()/MM] for p in F.Pads() if p.GetNumber()]; c['nets']=nets.get(r,{})
json.dump(C,open(f'/p/{PR}/parts.json','w')); print(PR,len(C),'parts',len({v for n in nets.values() for v in n.values()}),'nets')
