import re,sys,collections
def load(fn):
    t=open(fn).read(); toks=re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+',t); st=[[]]
    for k in toks:
        if k=='(': st.append([])
        elif k==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(k.strip('"') if k.startswith('"') else k)
    r=st[0][0]; g=lambda x,k:[i for i in x if isinstance(i,list) and i[0]==k]; C={}; N={}
    for c in g(g(r,'components')[0],'comp'): C[g(c,'ref')[0][1]]=g(c,'value')[0][1]
    for n in g(g(r,'nets')[0],'net'): N[g(n,'name')[0][1]]=[(g(i,'ref')[0][1],g(i,'pin')[0][1]) for i in g(n,'node')]
    return C,N
if __name__=='__main__':
    C,N=load(f'/opt/k10/tmp/ppar_{sys.argv[1]}/net.net'); P=collections.defaultdict(dict)
    for n,v in N.items():
        for r,p in v: P[r][p]=n
    print(len(C),'parts',len(N),'nets; single-pin nets:',[n for n,v in N.items() if len(v)==1 and 'unconnected' not in n])
    for r in sys.argv[2:]: print(r,C[r],{p:P[r][p].split('/')[-1] if 'Net-' not in P[r][p] else '~'+' '.join(a+'.'+b for a,b in N[P[r][p]] if a!=r) for p in sorted(P[r],key=lambda q:(len(q),q))})
