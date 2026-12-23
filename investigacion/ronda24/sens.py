import subprocess,numpy as np,pandas as pd,os
from concurrent.futures import ThreadPoolExecutor
B='/home/claude/r17/'; ESC={'R':('hoy',0,14),'M':('hoy',0,29.1),'Z':('base',1476,14),'V':('n11',0,14)}
T={'3/3/3':(3,3,3,0),'4/4/3+5':(4,4,3,.05),'6/6/3+5':(6,6,3,.05),'6/6/6':(6,6,6,0)}
C=['W','e1','e2','e3','e4','e5','minx','comp','quem','prim','cerr']
def run(e,pre='3/3/3',pos='6/6/3+5',S=4172,NM=1,th=10000,ka=0,mas=0,anos=5,cap=1e4,nx=4,n=3000):
    b,k,p=ESC[e]; env={**os.environ,'CAP':str(cap),'HY':str(anos),'NX':str(nx),'G':str((1.13**anos-1)*.85+1)}
    o=subprocess.run(['./p3',B+b+'.bin',str(k),str(p-mas),str(S*cap/1e4),str(NM),*map(str,T[pre]),str(th),str(ka),str(n),*map(str,T[pos])],capture_output=True,text=True,env=env).stdout
    return pd.DataFrame(np.array(o.split(),float).reshape(-1,11),columns=C)
def f(nom,**k):
    with ThreadPoolExecutor(2) as ex: X=dict(zip(ESC,ex.map(lambda e:run(e,**k),ESC)))
    g={e:(x.W>=4e5).mean() for e,x in X.items()}; cap=k.get('cap',1e4); print(f"{nom:44s} M {g['M']:.0%} | promedio {np.mean(list(g.values())):.0%} | R {g['R']:.0%} Z {g['Z']:.0%} V {g['V']:.0%} | pierde dinero prom {np.mean([(x.W<cap-1).mean() for x in X.values()]):.0%}",flush=True); return X
if __name__=='__main__':
    X=f('0. plan ronda 23'); w=pd.concat(X.values()).W
    print('7. cantidad con 80% de probabilidad: M',round(X['M'].W.quantile(.2)),'promedio',round(w.quantile(.2)),'R',round(X['R'].W.quantile(.2)),'| 60%: M',round(X['M'].W.quantile(.4)),'prom',round(w.quantile(.4)))
    for nm in (1,2,4):
        for t in T: f(f'1. sin protección, {nm} cuentas, {t}',S=10000,NM=nm,pre=t,pos=t,n=1500)
    for c in (2e4,4e4,8e4): f(f'2. capital {c:.0f}',cap=c); f(f'2b. capital {c:.0f}, 4 cuentas a la vez',cap=c,NM=4)
    for nx in (8,12): f(f'3. {nx} cuentas tras el candado',nx=nx)
    for a in (7,8,10): f(f'4. {a} años',anos=a)
    for m in (5,10,15,20,30): f(f'5. ventaja +{m}/día',mas=m)
    f('6. 8 cuentas + 7 años',nx=8,anos=7); f('6. 8 cuentas + 7 años + 10/día',nx=8,anos=7,mas=10); f('6. 8 cuentas + ventaja +10',nx=8,mas=10); f('6. 12 cuentas + 10 años',nx=12,anos=10)
    for e,(b,k,p) in ESC.items():
        D=np.fromfile(B+b+'.bin'); N=len(D)//(4*78+3); q=N*78; co,cr=D[:q].reshape(N,78)[k:,-1],D[2*q:3*q].reshape(N,78)[k:,-1]; mo,mr=D[4*q:4*q+N][k:],D[4*q+N:4*q+2*N][k:]; g=mo*co+mr*cr; h=((mo>0)&(co!=0))|((mr>0)&(cr!=0)); print('ventaja neta $/día por MNQ',e,round((g-p*h).mean(),1),'desv',round(g.std()),'días',len(g))
