import sys,os,json,numpy as np; import divider as D; from iso import iso; from scipy.optimize import least_squares
db,w5,T=D.db,D.w5,D.T; dg=D.dg
CF={'top':(12,T['top'],4),'inner':(6,T['inner'],3.3),'outer':(6,T['outer'],3.3)}
def jt(nm,v,edge=.16,res=.36,f=(25.5,26.5,3)):
    d,p,h=CF[nm]; return D.fem(D.fuse(D.tee(0,0,-d,d,*p,h,-4.,v=list(v))),[],[(0,-4.,w5,50,-1),(-d,h,w5,50,1),(d,h,w5,50,1)],False,f,edge,res)[0]
if __name__=='__main__':
    for nm in sys.argv[1:]:
        best=[1e9]; n=[0]; R=dict(D.TJ); v0=np.array(R.get(nm,[1.]*6)); p=np.array(CF[nm][1]); p=p/p.sum()
        def res(v):
            n[0]+=1
            try: o=iso(jt,nm,list(map(float,v)))
            except Exception as e: print('fail',str(e)[-90:],flush=True); return np.full(9,5.)
            S=o['S']; r=10*np.log10(abs(S[:,1,0])**2/abs(S[:,2,0])**2*p[1]/p[0]); ph=dg(S[:,1,0]/S[:,2,0]); c=np.concatenate([abs(S[:,0,0])*12,r*2,ph/8]); s=(c**2).sum()
            if s<best[0]: best[0]=s; q=json.load(open('div_tee.json')) if os.path.exists('div_tee.json') else {}; q[nm]=list(map(float,v)); json.dump(q,open('div_tee.json','w')); print(nm,n[0],round(s,2),np.round(v,3),'in',np.round(db(S[:,0,0]),1),'split err',np.round(r,2),'phase',np.round(ph,1),'loss',np.round(-10*np.log10(abs(S[:,1,0])**2+abs(S[:,2,0])**2),2),round(o['t'],1),flush=True)
            return c
        least_squares(res,v0,bounds=([.5,.6,.5,.6,.5,.5],[1.5,1.5,1.5,1.5,1.5,1.7]),diff_step=.05,x_scale=.15,max_nfev=7,xtol=2e-3,ftol=3e-3)
