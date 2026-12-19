"""isolation = power into the transmit array / power out of the receive array's divider, both pointing at the same azimuth"""
from oe_full import *
def ev(c,t):
    o=pickle.load(open(HERE+f'F_{c}_b{t}.pkl','rb')); f=o['f']; p=np.array([abs(o['inc'][n])**2 for n in range(16)]).sum(0); out=[]
    for i in range(len(f)):
        ph=np.exp(-2j*np.pi*f[i]/299792458.*np.array(X16)*1e-3*np.sin(np.radians(t))); b=o['ref'][16:,i]; out.append(abs((w*ph)@b)**2/p[i])
    arr=10*np.log10(np.array(out)); tot=10*np.log10((abs(o['ref'][16:])**2).sum(0)/p); return f/1e9,arr,tot
if __name__=='__main__':
    R={}
    for c in ('abs','plain'):
        R[c]=dict(beams=[],max=[],f=[],c=[],tot=[])
        for t in (0,21,34,45):
            if not os.path.exists(HERE+f'F_{c}_b{t}.pkl'): continue
            f,a,tt=ev(c,t); i=(f>=25.7)&(f<=26.3); R[c]['beams'].append(t); R[c]['max'].append(float(a[i].max())); R[c]['f']=f.tolist(); R[c]['c'].append(a.tolist()); R[c]['tot'].append(float(tt[i].max())); print(c,t,'worst %.1f mean %.1f, all columns together %.1f'%(a[i].max(),10*np.log10((10**(a[i]/10)).mean()),tt[i].max()))
        if R[c]['max']: R[c]['worst']=max(R[c]['max'])
    json.dump(R,open('iso.json','w'))
