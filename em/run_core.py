from core_rf import *
import core_rf as K
def spl(**k): return K.fem(**K.SPL,**k)
def rep(o):
    for i,f in enumerate(o['f']):
        s=o['S'][i]; print('%.2f S11 %.1f | S21 %.2f S31 %.2f dphi %.1f | S22 %.1f S33 %.1f iso %.1f | R %.1f'%(f/1e9,db(s[0,0]),db(s[1,0]),db(s[2,0]),np.degrees(np.angle(s[2,0]/s[1,0])),db(s[1,1]),db(s[2,2]),db(s[2,1]),db(s[3,0])),flush=True)
    print('tets',o['tets'],'t %.0f'%o['t'],flush=True)
W2=dict(lo2=dict(win=(26,21.5,35,31),ports=[(28.6,23.5,'x',-1,50),(32.,29.5,'y',1,50)]),lo1=dict(win=(30,32,34,46),ports=[(32.,33.,'y',-1,50),(32.,45.,'y',1,50)]),rx=dict(win=(0,21.5,9.6,26.5),ports=[(1.2,24.,'x',-1,50),(8.6,24.,'x',1,50)]),mx=dict(win=(11.2,21.5,16.6,26.5),ports=[(12.,24.,'x',-1,50),(15.4,24.,'x',1,50)]),tx=dict(win=(0,62,16.6,67.5),ports=[(1.2,65.,'x',-1,50),(15.4,65.,'x',1,50)]),pa=dict(win=(19.4,62,29,67.5),ports=[(20.6,65.,'x',-1,50),(28.0,65.,'x',1,50)]))
def seg(n): return K.fem(**W2[n])
if __name__=='__main__' and sys.argv[1] in W2:
    for n in sys.argv[1:]:
        o=iso(seg,n); pickle.dump(o,open(f'core_{n}.pkl','wb')); print(n,o['tets'],np.round(db(o['S'][::3,0,0]),1),np.round(db(o['S'][::3,1,0]),3),np.round(np.degrees(np.angle(o['S'][::3,1,0]))),flush=True)
elif __name__=='__main__':
    n=sys.argv[1]; kw=dict(open=dict(),near=dict(),fin=dict(edge=.15,rs=.32,fmap=1),er=dict(er=3.66),lid=dict(lid=2.5),fine=dict(edge=.13,rs=.30),lid6=dict(lid=6.))[n]
    o=iso(spl,**kw); pickle.dump(o,open(f'core_spl_{n}.pkl','wb')); print(n); rep(o)
