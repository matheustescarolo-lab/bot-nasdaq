import subprocess,numpy as np,itertools,pandas as pd,os
from concurrent.futures import ThreadPoolExecutor
B='/home/claude/r17/'; ESC={'R':('hoy',0,14),'M':('hoy',0,29.1),'Z':('base',1476,14),'V':('n11',0,14),'N':('hoy',0,58.3)}
PO={'3/3/3':(3,3,3,0),'3/3/3+5':(3,3,3,.05),'4/4/3+5':(4,4,3,.05),'4/4/4+5':(4,4,4,.05),'6/6/3+5':(6,6,3,.05),'6/6/6':(6,6,6,0)}; PR={'3/3/3':(3,3,3,0),'4/4/4':(4,4,4,0)}
C=['W','e1','e2','e3','e4','e5','minx','comp','quem','prim','cerr']
def run(e,pre,pos,th,ka,R=1200,S=4172,**env):
    b,k,p=ESC[e]; o=subprocess.run(['./p2',B+b+'.bin',str(k),str(p),str(S),'1',*map(str,PR[pre]),str(th),str(ka),str(R),*map(str,PO[pos])],capture_output=True,text=True,env={**os.environ,**{a:str(v) for a,v in env.items()}}).stdout
    return pd.DataFrame(np.array(o.split(),float).reshape(-1,11),columns=C)
def fila(a): x=run(*a); return dict(zip(('e','pre','pos','th','ka'),a),F1=(x.W<9999).mean(),F2=(x.e5<0).mean(),G=(x.W>=4e5).mean(),med=x.W.median())
if __name__=='__main__':
    J=list(itertools.product(ESC,PR,PO,(3000,5000,10000),(0,.25,.5)))
    with ThreadPoolExecutor(2) as ex: d=pd.DataFrame(ex.map(fila,J)); d.to_csv('malla.csv',index=False)
    K=['pre','pos','th','ka']; p=d.pivot_table(index=K,columns='e',values=['F1','F2','G','med']); L=['R','M','Z','V']
    q=pd.DataFrame({'F1max':p.F1.max(axis=1),'F2':p.F2[L].mean(axis=1),'G':p.G[L].mean(axis=1),**{'G'+e:p.G[e] for e in 'RMZVN'},**{'med'+e:p.med[e]/1000 for e in 'RMZVN'}}); ok=q[(q.F1max<=.05)&(q.F2<=.10)]
    pd.set_option('display.width',200); print(len(ok),'de',len(q),'cumplen'); print(ok.sort_values('G',ascending=False).head(16).round(3).to_string()); print('sin límites'); print(q.sort_values('G',ascending=False).head(4).round(3).to_string())
