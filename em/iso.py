import os,pickle,subprocess,sys,tempfile
def iso(fn_,*a,**k):
    """run a field solve in a fresh interpreter, so that its memory is returned afterwards"""
    m=fn_.__module__; m=os.path.basename(sys.argv[0])[:-3] if m=='__main__' else m
    d=tempfile.mkdtemp(); pickle.dump((m,fn_.__name__,a,k),open(d+'/i','wb'))
    r=subprocess.run([sys.executable,'-c',f"import pickle,sys,importlib\nm,n,a,k=pickle.load(open('{d}/i','rb'))\nr=getattr(importlib.import_module(m),n)(*a,**k)\npickle.dump(r,open('{d}/o','wb'))"],capture_output=True,text=True)
    if not os.path.exists(d+'/o'): raise RuntimeError(f'exit {r.returncode} '+r.stderr[-160:])
    o=pickle.load(open(d+'/o','rb')); os.remove(d+'/o'); os.remove(d+'/i'); os.rmdir(d); return o
