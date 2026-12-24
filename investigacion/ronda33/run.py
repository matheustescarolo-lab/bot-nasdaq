import subprocess,numpy as np
B='/home/claude/r17/'; E={'R':('hoy',0,3),'Z':('base',1476,3),'V':('n11',0,3),'N':('hoy',0,58.3)}
def run(e,be,bf,n=6000): b,k,p=E[e]; return np.array(subprocess.run(['./t',B+b+'.bin',str(k),str(p),str(be),str(bf),str(n)],capture_output=True,text=True).stdout.split(),float).reshape(-1,5)
if __name__=='__main__':
    L=[]
    for be in (1,2,3,4,5):
        for bf in (1,2,3):
            X={e:run(e,be,bf) for e in E}; m=np.mean([np.median(X[e][:,0]) for e in 'RZV']); L.append((m,be,bf,X))
    for m,be,bf,X in sorted(L,key=lambda x:-x[0])[:4]+[min(L,key=lambda x:x[0])]:
        print(f'examen {be} / fondeada {bf}: mediana prom {m:6.0f} | pierde prom {np.mean([(X[e][:,0]<0).mean() for e in "RZV"]):.0%} |',' '.join(f"{e} med {np.median(x[:,0]):.0f} media {x[:,0].mean():.0f} pierde {(x[:,0]<0).mean():.0%} cobra {(x[:,3]>=0).mean():.0%} 1.er mes {np.median(x[x[:,3]>=0,3])/21:.1f} quema {x[:,2].mean():.0f} peor10 {np.quantile(x[:,0],.1):.0f};" for e,x in X.items()))
