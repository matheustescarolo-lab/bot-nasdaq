from sens import *
for F in (7,):
    for a in (5,6,7,8):
        X={e:run(e,mas=14-F,n=4000,anos=a) for e in 'RZV'}; w=pd.concat(X.values()).W; print(F,a,'años',{e:f'{(x.W>=4e5).mean():.0%}' for e,x in X.items()},'prom',f'{(w>=4e5).mean():.0%}','≥100k',f'{(w>=1e5).mean():.0%}','≥200k',f'{(w>=2e5).mean():.0%}','mediana',round(w.median()),'pierde',f'{(w<9999).mean():.1%}',flush=True)
# costo extra medido: 12 entradas ORB a 2.19 pts, 14 de ruido a 4.42 pts; base 1.5 y 2 pts; US$2 por punto; 15 días
print('extra medido $/día por MNQ',round((12*(2.19-1.5)+14*(4.42-2))*2/15,2),'| real - simulado 2-18 dic por día y MNQ',round((5189-5062)/13/6,2))
