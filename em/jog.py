import numpy as np, divider as D; from iso import iso
w=D.w5; seg,corner=D.seg,D.corner
def jogP(h,dx=2.08,L=2.): return [seg((0,-L),(0,-w/2),w),corner(0,0,w,-1,-1),seg((-w/2,0),(-dx+w/2,0),w),corner(-dx,0,w,1,1),seg((-dx,w/2),(-dx,L),w)]
def j(h,straight=False):
    P=jogP(h) if not straight else [seg((0,-2),(0,2),w)]; return D.fem(D.fuse(P),[],[(0,-2.,w,50,-1),(0 if straight else -2.08,2.,w,50,1)],False,(25.,27.,5),.14,.32)[0]
if __name__=='__main__':
    for s in (False,True): o=iso(j,1.,s); S=o['S']; print(s,np.round(20*np.log10(abs(S[:,0,0])),1),np.round(20*np.log10(abs(S[:,1,0])),2),np.round(np.angle(S[:,1,0],deg=True)))
