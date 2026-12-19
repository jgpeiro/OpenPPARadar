import pcbnew
for _n in dir(pcbnew):          # SWIG iterators of this build lack Python-3 next()
    _c=getattr(pcbnew,_n)
    if isinstance(_c,type) and hasattr(_c,'iterator') and hasattr(_c,'size'): _c.__iter__=lambda s:iter([(lambda v:v.Cast() if hasattr(v,'Cast') else v)(s[i]) for i in range(s.size())])
