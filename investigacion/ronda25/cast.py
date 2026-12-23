from sens import *; import math
d=pd.read_csv('/home/claude/work/diario_21dez.csv'); x=d.por_base; print('vivo: días',len(d),'media por MNQ base',round(x.mean(),1),'desv',round(x.std()),'error',round(x.std()/len(x)**.5,1),'| total',round(d.total.sum(),2),'| backtest 36.2/día; realista 23.4')
for F in (0,4,7,14):
    X={}
    for e in 'RZV': X[e]=run(e,mas=14-F,n=4000)
    D=lambda e:X[e]; print(f'fricción {F:2d}:',' | '.join(f"{e} ≥400k {(X[e].W>=4e5).mean():.0%} mediana {X[e].W.median()/1000:.0f}k bajo banco {(X[e].e5<0).mean():.0%}" for e in X),'| promedio de las 3 épocas',f"{np.mean([(X[e].W>=4e5).mean() for e in X]):.0%}",'cantidad con 80%',round(pd.concat(X.values()).W.quantile(.2)))
tp,sl,be,rr=26,24,8,1.5; n=tp+sl+be; m=(tp*rr-sl)/n; s=math.sqrt((tp*rr**2+sl)/n-m*m); se=s/n**.5; print(f'SERCHCJ: {m:.3f}R por operación, error {se:.3f}, t {m/se:.2f}, IC95 {m-1.96*se:.2f} a {m+1.96*se:.2f}')
for q,nm in ((m-1.96*se,'bajo'),(m/2,'mitad'),(m,'observado'),(m+1.96*se,'alto')): print(nm,'US$ al año por cuenta',round(q*175*250),'| 5 cuentas, 5 años, 90%:',round(q*175*250*25*.9))
