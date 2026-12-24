from corre import *
H=dict(B0=5017.52,ND=14)
def tab(n,e):
    d=junta(R=20000,sem=(404,505),**{**H,**e}); d['neto']=d.inc-d.tx; g=d.sort_values('y').groupby('id'); print('=====',n,len(d)//5,'rutas')
    q=(1e4+g.neto.sum()-g.cap.last()).abs(); print('descuadre >$5: %.2f%%'%(100*(q>5).mean()))
    for y,h in d.groupby('y'):
        a,b=h.neto.quantile([.45,.55]); z=h[(h.neto>=a)&(h.neto<=b)]; print(2027+y,'med neto %.0f cap %.0f'%(h.neto.median(),h.cap.median()),{k:int(round(z[k].mean(),-2)) for k in ('cob','own','ret','srv','tx','neto')},'cuentas compradas med %.0f quemadas %.0f'%(h.comp.median(),h.quem.median()),'sin dinero %.0f%%'%(100*((h.cap<590)&(h.na==0)).mean()))
    f=d[d.y==4]; r=res(d); print({k:round(float(v),1) for k,v in r.items()},'cap p10/25/50/75/90',f.cap.quantile([.1,.25,.5,.75,.9]).round(-2).tolist(),'| acaba >10k %.0f%%'%(100*(f.cap>1e4).mean()),'| neto5 p25/75',f.neto.quantile([.25,.75]).round(-2).tolist())
    for k in ('f1','fon','m1','m2','m3'): v=f[k]; print('  ',k,'%.0f%%'%(100*(v>=0).mean()),'p25/50/75',v[v>=0].quantile([.25,.5,.75]).tolist(),end=' ')
    print('\n   total 5 años: retos',g.ret.sum().median(),'compradas',g.comp.sum().median(),'quemadas',g.quem.sum().median(),'cobros',g.cob.sum().median(),'propio gastado',(1e4-f.mn.clip(lower=0)).quantile([.25,.5,.75,.9]).round(-2).tolist(),'primer año quiebra')
tab('CENTRAL sorteada 28±25',{})
for n,m in (('TESTS 55',55),('MITAD 28',28),('historia 34',34),('SIN VENTAJA 0',0),('PIERDE -10',-10)): tab(n,dict(MU=m,SD=0))
print('sin cierres de FTMO:'); 
for m in (55,28,0): print(m,{k:round(float(v),1) for k,v in res(junta(R=10000,**{**H,'MU':m,'SD':0,'HZ':0})).items()})
print('central sin cierres',{k:round(float(v),1) for k,v in res(junta(R=10000,**{**H,'HZ':0})).items()})
