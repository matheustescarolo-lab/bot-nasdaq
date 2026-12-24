import os,subprocess,numpy as np
B='/home/claude/r17/'; E={'R':('hoy',0,3),'Z':('base',1476,3),'V':('n11',0,3),'N':('hoy',0,58.3)}
def run(e,be,bf,n=6000,**k): b,o,p=E[e]; return np.array(subprocess.run(['./t2',B+b+'.bin',str(o),str(p),str(be),str(bf),str(n)],capture_output=True,text=True,env={**os.environ,**{a:str(v) for a,v in k.items()}}).stdout.split(),float).reshape(-1,5)
for cm in (99,2,1):
    for be,bf in ((4,2),(3,2),(2,1),(2,2)):
        X={e:run(e,be,bf,CM=cm) for e in E}; print('compras/mes',cm,f'{be}/{bf}',' '.join(f"{e} {np.median(x[:,0]):.0f} (pierde {(x[:,0]<0).mean():.0%}, quema {x[:,2].mean():.0f})" for e,x in X.items()),'| prom RZV',round(np.mean([np.median(X[e][:,0]) for e in 'RZV'])),f"{np.mean([(X[e][:,0]<0).mean() for e in 'RZV']):.0%}",'peor bolsillo p10',round(np.quantile(np.concatenate([X[e][:,1] for e in 'RZV']),.1)))
