import sys,json,pickle; import divider as D; from iso import iso
def job(**k): o,s,d=D.solve(**k); return o
if __name__=='__main__':
    for a in sys.argv[2:]:
        kw=json.loads(a); o=iso(job,**kw); pickle.dump(o,open(sys.argv[1],'wb')); print(kw,'t',round(o['t']),flush=True); D.show(o)
