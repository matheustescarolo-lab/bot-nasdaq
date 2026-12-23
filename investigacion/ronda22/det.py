from malla import *
W=(4172,1,'3/3/3',5000,.5)
print('por año: % que va por debajo del banco | mediana de ventaja sobre el banco en US$ de hoy')
for nx in (4,1):
    print('tras el candado hasta',nx,'cuentas')
    for e in 'RMZVN':
        x=run(e,*W,R=5000,NX=nx); q=x.prim.replace(-1,np.nan); print(e,[f'{(x[f"e{i}"]<0).mean():.0%}' for i in range(1,6)],'final p10/p25/med/p75 (mil)',(x.W.quantile([.1,.25,.5,.75])/1000).round(0).tolist(),'candado',f'{x.cerr.mean():.0%}','1.er cobro mes',round(q.median()/21,1),'cobra año 1',f'{(q<252).mean():.0%}','máx arriesgado med/p90',(-x.minx.quantile([.5,.1])).round(0).tolist(),'peor final',int(x.W.min()),'retos',x.comp.median(),'gana ≥1.5× banco',f'{(x.W>25740).mean():.0%}')
