from oe_iso import *
db=lambda v:20*np.log10(np.abs(v)+1e-12)
if __name__=='__main__':
    for fi,co,nz in ((.2,.5,3),(.15,.4,4),(.1,.3,6)):
        o=run(f'c1_{nz}',[0.],walls=True,single=True,fine=fi,coarse=co,nz=nz,threads=2); s=o['ref'][0]/o['inc'][0]; print('t %.0f'%o['t'],[(round(o['f'][i]/1e9,2),round(float(db(s[i])),1)) for i in range(0,81,8)],flush=True)
