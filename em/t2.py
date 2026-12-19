from pbit import *
for t in ('45','180','45'):
    v=json.load(open(f'pb_{t}.json')); o=iso(run,*geo(v)); r=rep(o); print(t,round(o['t'],1),{k:np.round(x,1).tolist() for k,x in r.items()},flush=True)
