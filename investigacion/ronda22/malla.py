import subprocess,numpy as np,itertools,pandas as pd,os
from concurrent.futures import ThreadPoolExecutor
B='/home/claude/r17/'; ESC={'R':('hoy',0,14),'M':('hoy',0,29.1),'Z':('base',1476,14),'V':('n11',0,14),'N':('hoy',0,58.3)}
TAM={'6/6/6':(6,6,6,0),'4/4/4':(4,4,4,0),'3/3/3':(3,3,3,0),'6/6/3+5':(6,6,3,.05),'4/4/3+5':(4,4,3,.05),'3/3/3+5':(3,3,3,.05)}
C=['W','e1','e2','e3','e4','e5','minx','comp','quem','prim','cerr']
def run(e,S,NM,tam,th,ka,R=1200,**env):
    b,k,p=ESC[e] if isinstance(e,str) else e; o=subprocess.run(['./p',B+b+'.bin',str(k),str(p),str(S),str(NM),*map(str,TAM[tam]),str(th),str(ka),str(R)],capture_output=True,text=True,env={**os.environ,**{a:str(v) for a,v in env.items()}}).stdout
    return pd.DataFrame(np.array(o.split(),float).reshape(-1,11),columns=C)
def fila(a):
    e,S,NM,tam,th,ka=a; x=run(*a); return dict(e=e,S=S,NM=NM,tam=tam,th=th,ka=ka,F1=(x.W<10000-1).mean(),F2=(x.e5<0).mean(),med=x.W.median(),p10=x.W.quantile(.1),F2a1=(x.e1<0).mean(),F2a2=(x.e2<0).mean(),F2a3=(x.e3<0).mean(),comp=x.comp.median(),peor=x.W.min())
if __name__=='__main__':
    J=list(itertools.product(ESC,(2000,4172,10000),(1,2,4),TAM,(1000,5000),(0,.5,.8)))
    with ThreadPoolExecutor(2) as ex:
        L=[]
        for i,x in enumerate(ex.map(fila,J)):
            L.append(x)
            if i%50==0: pd.DataFrame(L).to_csv('malla.csv',index=False); print(i,flush=True)
        d=pd.DataFrame(L); d.to_csv('malla.csv',index=False)
    print(len(d))
