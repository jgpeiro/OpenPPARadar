from oe_2d import *
V={'plain10':dict(g=10.),'plain30':dict(g=30.),'slot10':dict(g=10.,slot=True),
 'abs5':dict(g=10.,strip=dict(y0=45.,y1=61.,h=5.)),'abs8':dict(g=10.,strip=dict(y0=45.,y1=61.,h=8.)),
 'wall8':dict(g=10.,wall=dict(y=57.5,h=8.)),
 'win':dict(g=10.,window=dict(z=6.,t=3.5,er=2.8),H=14.),'winabs':dict(g=10.,window=dict(z=6.,t=3.5,er=2.8),H=14.,strip=dict(y0=45.,y1=61.,h=6.)),'winabsw':dict(g=10.,window=dict(z=6.,t=3.5,er=2.8),H=14.,strip=dict(y0=34.,y1=78.,h=6.))}
if __name__=='__main__':
    for n in sys.argv[1:]:
        o=run('v_'+n,[0.],walls=True,fine=.15,coarse=.45,nz=4,threads=1,verbose=False,**V[n]); a=o['ref'][1]/o['inc'][0]; s=o['ref'][0]/o['inc'][0]; c=db(a/np.sqrt(1-abs(s)**2)); i=(o['f']>=25.5e9)&(o['f']<=26.5e9); print('>>',n,'cells %.2fM t %.0f'%(o['cells']/1e6,o['t']),'coupling max %.1f'%c[i].max(),'mean %.1f'%(10*np.log10((10**(c[i]/10)).mean())),np.round(c[i][::8],1),flush=True)
