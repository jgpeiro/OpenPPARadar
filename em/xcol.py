from column import *; from iso import iso
Lp,Lc,Ll,yo,wl=json.load(open('col7_best.json')); P7=dict(n=7,W=[3.4]*4,Lp=Lp,Lc=Lc,Ll=Ll,wl=wl,yo=yo)
def go(e,r): return col(P7,f=(25,27,17),edge=e,res=r)
if __name__=='__main__':
    o=iso(go,.18,.24); pickle.dump(o,open('xcol_em.pkl','wb')); print(o['t'],np.round(o['f'][::2]/1e9,2),np.round(20*np.log10(abs(o['S'][::2])),1))
