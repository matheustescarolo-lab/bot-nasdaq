from malla import *
W=('3/3/3','6/6/3+5',10000,0); W22=('3/3/3','3/3/3',5000,.5); ESC.update({'H':('base',0,14),'Hm':('base',0,19.5),'Zm':('base',1476,19.5)}); L='RMZV'
def l(n,pl,R=6000,es=L,**k):
    X={e:run(e,*pl,R=R,**k) for e in es}; print(f'{n:28s} F1 máx {max((x.W<9999).mean() for x in X.values()):.1%} | F2 {np.mean([(x.e5<0).mean() for x in X.values()]):.1%} | ≥400k prom {np.mean([(x.W>=4e5).mean() for x in X.values()]):.1%}',' '.join(f'{e} {(x.W>=4e5).mean():.0%}/{x.W.median()/1000:.0f}k' for e,x in X.items()),flush=True); return X
X=l('GANADOR',W); l('plan de la ronda 22',W22); l('otra semilla',W,SEED=7); l('bloques 10',W,LB=10); l('bloques 60',W,LB=60); l('reto $650',W,PR=650); l('FTMO cierra 10%/año',W,HZ=.1); l('sin ventaja',W,es='N'); l('dólares históricos 14 / 19.5',W,es=['H','Hm']); l('2025-26 media ventaja',W,es=['Zm']); l('FTMO 10%/año + dólares hist.',W,es=['H'],HZ=.1)
print('\ncamino: riqueza total en US$ (mil) al cierre de cada año, p25 / mediana / p75 y % bajo el banco'); g=1.716**(1/5)
for e in L:
    x=X[e]; print(e,' | '.join(f'A{i}: '+'/'.join(f'{v/1000:.0f}' for v in ((1e4+x[f"e{i}"])*g**i).quantile([.25,.5,.75]))+f' ({(x[f"e{i}"]<0).mean():.0%})' for i in range(1,6)),'| cobros 1.º mes',round(x.prim.replace(-1,np.nan).median()/21,1),'retos',x.comp.median(),'≥100k',f'{(x.W>=1e5).mean():.0%}','≥50k',f'{(x.W>=5e4).mean():.0%}')
T=pd.concat(X.values()); w2=(1e4+T.e2)*g**2; w1=(1e4+T.e1)*g
print('\nseñales (cuatro mercados juntos): P(≥400k al final) según riqueza al año 1 y 2')
for n,w,c in (('año 1',w1,(0,11.4e3,25e3,50e3,1e9)),('año 2',w2,(0,13e3,40e3,80e3,150e3,1e9))): print(n,[(f'{int(a/1000)}-{int(min(b,9.99e5)/1000)}k',f'{((w>=a)&(w<b)).mean():.0%} rutas',f'{(T.W[(w>=a)&(w<b)]>=4e5).mean():.0%}') for a,b in zip(c,c[1:])])
