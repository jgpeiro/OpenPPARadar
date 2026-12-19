"""tunes the parts of the divider one by one: Wilkinson, then the three unequal T junctions"""
import sys,json,numpy as np; import divider as D; from iso import iso; from scipy.optimize import least_squares
db,w5=D.db,D.w5
def jw(v,edge=.16,res=.36):
    a,r=D.wilk(0,0,4.,-3.,list(v)); return D.fem(D.fuse(a),[r],[(0,-3.,w5,50,-1),(-3,4.,w5,50,1),(3,4.,w5,50,1)],False,edge=edge,res=res)[0]
if __name__=='__main__':
    best=[1e9]; n=[0]; v0=np.array(D.WK)
    def res(u):
        v=v0*u; n[0]+=1
        try: o=iso(jw,list(v))
        except Exception as e: print('fail',str(e)[-90:],flush=True); return np.full(12,5.)
        S=o['S']; c=np.concatenate([abs(S[:,0,0])*10,abs(S[:,1,1])*10,abs(S[:,2,1])*10,(db(S[:,1,0])+3.01)*2]); s=(c**2).sum()
        if s<best[0]: best[0]=s; json.dump(list(map(float,v)),open('div_wk.json','w')); print(n[0],round(s,2),np.round(v,3),'in',np.round(db(S[:,0,0]),1),'out',np.round(db(S[:,1,1]),1),'iso',np.round(db(S[:,2,1]),1),'S21',np.round(db(S[:,1,0]),2),o['tets'],round(o['t'],1),flush=True)
        return c
    least_squares(res,np.ones(5),bounds=([.8,.6,.8,.75,.6],[1.5,1.9,1.4,1.9,1.4]),diff_step=.05,x_scale=.15,max_nfev=8,xtol=2e-3,ftol=3e-3)
